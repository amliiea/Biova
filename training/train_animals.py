"""BIOVA Animal Model Training (MobileNetV2 transfer learning).

Pemakaian:
    python training/train_animals.py jenis      # model spesies (Angsa, Ayam, ..., Rusa, Rusa Tutul)
    python training/train_animals.py kelompok   # model kelompok (Amfibi, Aves, ...)

Dataset: satu folder per kelas, nama folder = nama label persis.
    datasets/hewan_jenis/<Kelas>/*.jpg
    datasets/hewan_kelompok/<Kelas>/*.jpg
Hasil disimpan sebagai *_baru.keras + *_baru.json (list label, urutan = urutan output model).
"""

import argparse
import json
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
os.environ.setdefault("KERAS_HOME", str(BASE_DIR / ".keras"))
os.environ.setdefault("MPLCONFIGDIR", str(BASE_DIR / ".matplotlib"))

import numpy as np
import tensorflow as tf
from tensorflow.keras import layers, models
from tensorflow.keras.applications import MobileNetV2

OUT_DIR = BASE_DIR / "models" / "backend_flow"

CONFIGS = {
    "jenis": {
        "dataset": BASE_DIR / "datasets" / "hewan_jenis",
        "model": OUT_DIR / "model_jenis_baru.keras",
        "labels": OUT_DIR / "label_jenis_baru.json",
    },
    "kelompok": {
        "dataset": BASE_DIR / "datasets" / "hewan_kelompok",
        "model": OUT_DIR / "model_hewan_ft_baru.keras",
        "labels": OUT_DIR / "label_kelompok_baru.json",
    },
}

IMG_SIZE = (224, 224)
BATCH_SIZE = 32
EPOCHS_HEAD = 10      # tahap 1: hanya melatih lapisan atas
EPOCHS_FINE = 8       # tahap 2: fine-tune sebagian MobileNetV2
FINE_TUNE_LAYERS = 30
SEED = 42

# Set False kalau preprocessing (bagi 255) sudah dilakukan di kode aplikasi.
# Cek: grep -n "255\|preprocess" services/backend_flow/model_service.py
NORMALIZE_IN_MODEL = True


def load_data(dataset_dir: Path):
    kwargs = dict(validation_split=0.2, seed=SEED, image_size=IMG_SIZE, batch_size=BATCH_SIZE)
    train_ds = tf.keras.utils.image_dataset_from_directory(dataset_dir, subset="training", **kwargs)
    val_ds = tf.keras.utils.image_dataset_from_directory(dataset_dir, subset="validation", **kwargs)
    class_names = train_ds.class_names
    train_ds = train_ds.prefetch(tf.data.AUTOTUNE)
    val_ds = val_ds.prefetch(tf.data.AUTOTUNE)
    return train_ds, val_ds, class_names


def class_weights(dataset_dir: Path, class_names):
    """Bobot kelas agar kelas dengan foto sedikit tidak diabaikan."""
    exts = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
    counts = [
        sum(1 for p in (dataset_dir / c).iterdir() if p.suffix.lower() in exts)
        for c in class_names
    ]
    total, n = sum(counts), len(counts)
    print("Jumlah foto per kelas:", dict(zip(class_names, counts)))
    return {i: total / (n * max(c, 1)) for i, c in enumerate(counts)}


def build_model(num_classes: int):
    augment = tf.keras.Sequential([
        layers.RandomFlip("horizontal"),
        layers.RandomRotation(0.15),
        layers.RandomZoom(0.15),
        layers.RandomContrast(0.15),
    ])
    base = MobileNetV2(input_shape=(*IMG_SIZE, 3), include_top=False, weights="imagenet")
    base.trainable = False

    inputs = tf.keras.Input(shape=(*IMG_SIZE, 3))
    x = augment(inputs)
    if NORMALIZE_IN_MODEL:
        x = layers.Rescaling(1.0 / 255)(x)
    x = base(x, training=False)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dropout(0.3)(x)
    outputs = layers.Dense(num_classes, activation="softmax")(x)
    return models.Model(inputs, outputs), base


def compile_model(model, lr):
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=lr),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )


def report(model, val_ds, class_names):
    y_true, y_pred = [], []
    for images, labels in val_ds:
        y_true.extend(labels.numpy())
        y_pred.extend(np.argmax(model.predict(images, verbose=0), axis=1))
    y_true, y_pred = np.array(y_true), np.array(y_pred)
    print("\n=== Akurasi per kelas (validasi) ===")
    for i, name in enumerate(class_names):
        mask = y_true == i
        acc = (y_pred[mask] == i).mean() * 100 if mask.any() else 0
        print(f"{name:15s} {acc:5.1f}%  ({mask.sum()} foto)")
    print(f"Total: {(y_true == y_pred).mean() * 100:.1f}%")


def train(mode: str):
    cfg = CONFIGS[mode]
    dataset_dir = cfg["dataset"]
    print(f"=== Latih model '{mode}' ===\nDataset: {dataset_dir}")

    if not dataset_dir.exists() or not any(dataset_dir.iterdir()):
        print("Dataset kosong/tidak ditemukan. Isi folder kelas dengan foto dulu.")
        return

    train_ds, val_ds, class_names = load_data(dataset_dir)
    print("Kelas (urutan output model):", class_names)
    weights = class_weights(dataset_dir, class_names)

    model, base = build_model(len(class_names))
    callbacks = [
        tf.keras.callbacks.EarlyStopping(monitor="val_accuracy", patience=4, restore_best_weights=True),
    ]

    # Tahap 1: latih lapisan atas saja
    compile_model(model, 1e-3)
    model.fit(train_ds, validation_data=val_ds, epochs=EPOCHS_HEAD,
              class_weight=weights, callbacks=callbacks)

    # Tahap 2: fine-tune sebagian lapisan akhir dengan learning rate kecil
    base.trainable = True
    for layer in base.layers[:-FINE_TUNE_LAYERS]:
        layer.trainable = False
    compile_model(model, 1e-5)
    model.fit(train_ds, validation_data=val_ds, epochs=EPOCHS_FINE,
              class_weight=weights, callbacks=callbacks)

    report(model, val_ds, class_names)

    cfg["model"].parent.mkdir(parents=True, exist_ok=True)
    model.save(str(cfg["model"]))
    with open(cfg["labels"], "w", encoding="utf-8") as f:
        json.dump(class_names, f, ensure_ascii=False)
    print(f"\nModel : {cfg['model']}\nLabel : {cfg['labels']}")
    print("Cek hasil, lalu ganti nama file _baru jadi nama aslinya kalau sudah bagus.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=CONFIGS.keys())
    train(parser.parse_args().mode)