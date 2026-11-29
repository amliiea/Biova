"""BIOVA User Profile View with account details, activity, and logout controls."""

import streamlit as st
import base64
import html
from pathlib import Path
from streamlit_cropper import st_cropper
from components.icons import render_icon
from components.navigation import navigate_to, render_home_nav, render_bottom_nav
from services.game_service import get_user_stats
from services.leaderboard_service import get_leaderboard
from components.i18n import t
from services.profile_service import (
    crop_profile_photo_from_box,
    get_profile_photo_path,
    prepare_profile_photo_crop,
    validate_and_save_profile_photo,
)


def render_profile():
    """Renders the User Profile screen."""
    user = st.session_state.get("authenticated_user")
    if not user:
        navigate_to("login")
        return

    if st.session_state.pop("reset_profile_photo_widget", False):
        st.session_state.pop("profile_photo_upload", None)

    st.markdown('<div class="biova-profile-header-spacer"></div>', unsafe_allow_html=True)
    render_home_nav(current_active="profile")

    stats = get_user_stats(user["id"])

    username = html.escape(str(user["username"]), quote=True)
    email = html.escape(str(user["email"]), quote=True)
    photo = get_profile_photo_path(user["id"])
    if photo:
        photo_data = base64.b64encode(photo.read_bytes()).decode("ascii")
        avatar_html = (
            f'<img class="biova-profile-avatar__image" src="data:image/png;base64,{photo_data}" '
            f'alt="{username}">'
        )
    else:
        avatar_html = render_icon(
            "pengguna",
            112,
            "biova-icon--category",
            t("profile.edit_photo"),
        )

    with st.container(key="biova-profile-card"):
        photo_edit_open = st.session_state.get("profile_photo_edit_open", False)
        with st.container(key="biova-profile-top"):
            avatar_col, user_col, edit_col = st.columns([0.8, 2.5, 1.5], gap="small", vertical_alignment="center")
            with avatar_col:
                st.markdown(
                    f'<div class="biova-profile-avatar">{avatar_html}</div>',
                    unsafe_allow_html=True,
                )
            with user_col:
                st.markdown(
                    f'<div class="biova-profile-main"><h2>{username}</h2><p class="biova-profile-email">{email}</p></div>',
                    unsafe_allow_html=True,
                )
            with edit_col:
                if st.button(
                    t("profile.back") if photo_edit_open else t("profile.edit_photo"),
                    key="profile_photo_edit_toggle",
                    use_container_width=True,
                    type="secondary",
                ):
                    if photo_edit_open:
                        st.session_state["profile_photo_edit_open"] = False
                        st.session_state.pop("profile_photo_upload", None)
                        st.session_state["profile_photo_crop_instance"] = (
                            st.session_state.get("profile_photo_crop_instance", 0) + 1
                        )
                    else:
                        st.session_state["profile_photo_edit_open"] = True
                        st.session_state["profile_photo_crop_instance"] = (
                            st.session_state.get("profile_photo_crop_instance", 0) + 1
                        )
                    st.rerun()

        photo_edit_open = st.session_state.get("profile_photo_edit_open", False)
        uploaded_photo = st.session_state.get("profile_photo_upload") if photo_edit_open else None
        if uploaded_photo:
            with st.container(key="biova-profile-photo-editor"):
                try:
                    source_photo, crop_canvas, crop_layout, default_box = prepare_profile_photo_crop(uploaded_photo)
                except Exception as error:
                    st.error(str(error) or "Foto tidak dapat dibuka.")
                    source_photo = crop_canvas = crop_layout = default_box = None

                crop_box = None
                if crop_canvas is not None:
                    crop_box = st_cropper(
                        crop_canvas,
                        realtime_update=True,
                        default_coords=default_box,
                        box_color="#4A6648",
                        aspect_ratio=(1, 1),
                        return_type="box",
                        key=f"profile_photo_crop_{st.session_state.get('profile_photo_crop_instance', 0)}",
                        should_resize_image=False,
                        stroke_width=3,
                    )
                    if crop_box:
                        cropped_photo = crop_profile_photo_from_box(source_photo, crop_box, crop_layout)
                    else:
                        cropped_photo = crop_profile_photo_from_box(
                            source_photo,
                            {
                                "left": default_box[0],
                                "top": default_box[2],
                                "width": default_box[1] - default_box[0],
                                "height": default_box[3] - default_box[2],
                            },
                            crop_layout,
                        )
                else:
                    cropped_photo = None

                save_col, cancel_col = st.columns(2)
                with save_col:
                    if st.button(t("profile.save_photo"), key="save_profile_photo", use_container_width=True):
                        if cropped_photo is None:
                            st.error("Pilih foto yang valid sebelum menyimpan.")
                            return
                        success, message, _ = validate_and_save_profile_photo(
                            user["id"], uploaded_photo, cropped_image=cropped_photo
                        )
                        if success:
                            st.success(message)
                            st.session_state["profile_photo_edit_open"] = False
                            st.session_state["reset_profile_photo_widget"] = True
                            st.rerun()
                        else:
                            st.error(message)
                with cancel_col:
                    if st.button(t("profile.cancel"), key="cancel_profile_photo", type="secondary", use_container_width=True):
                        st.session_state["profile_photo_edit_open"] = False
                        st.session_state["reset_profile_photo_widget"] = True
                        st.rerun()

        if photo_edit_open:
            with st.container(key="biova-profile-upload-control"):
                st.file_uploader(
                    t("profile.edit_photo"),
                    type=["jpg", "jpeg", "png", "webp"],
                    accept_multiple_files=False,
                    key="profile_photo_upload",
                    label_visibility="collapsed",
                )

        if not st.session_state.get("profile_photo_edit_open", False):
            st.markdown(
                f"""
                <div class="biova-profile-stat">
                    <div class="biova-profile-stat__icon">
                        {render_icon("bintang", 48, "biova-icon--reward", t("common.total_stars"))}
                    </div>
                    <div class="biova-profile-stat__copy">
                        <strong>{stats["stars"]}</strong>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            if st.button(t("profile.logout"), key="btn_logout", type="secondary", use_container_width=True):
                if getattr(st.user, "is_logged_in", False):
                    st.logout()
                    return
                st.session_state["authenticated_user"] = None
                st.session_state["is_authenticated"] = False
                st.session_state["user_stars"] = 0
                language = st.session_state.get("language", "id")
                for key in list(st.session_state.keys()):
                    if key not in {"language"}:
                        del st.session_state[key]
                st.session_state["language"] = language
                st.session_state["authenticated_user"] = None
                st.session_state["is_authenticated"] = False
                st.session_state["current_page"] = "welcome"
                navigate_to("welcome")

    if not st.session_state.get("profile_photo_edit_open", False):
        leaders = get_leaderboard(limit=None)
        leaderboard_rows = []
        for row in leaders:
            leader_name = str(row.get("username") or "?")
            avatar = ""
            image_path = row.get("profile_photo_path")
            if image_path:
                try:
                    image_data = base64.b64encode(Path(image_path).read_bytes()).decode("ascii")
                    avatar = f'<img src="data:image/png;base64,{image_data}" alt="">'
                except (OSError, TypeError, ValueError):
                    avatar = ""
            if not avatar:
                initials = "".join(part[0] for part in leader_name.split()[:2]).upper() or "?"
                avatar = html.escape(initials)
            leaderboard_rows.append(
                f'<div class="biova-profile-leader-row">'
                f'<span class="biova-profile-leader-rank">{int(row["rank"])}</span>'
                f'<span class="biova-profile-leader-avatar">{avatar}</span>'
                f'<strong class="biova-profile-leader-name">{html.escape(leader_name)}</strong>'
                f'<span class="biova-profile-leader-stars">'
                f'{render_icon("bintang", 22, "biova-icon--reward", "Bintang")} '
                f'{int(row.get("stars") or 0)}</span></div>'
            )
        st.markdown(
            '<section class="biova-profile-leaderboard">'
            '<h3>PAPAN PERINGKAT</h3>'
            f'<div class="biova-profile-leader-list">{"".join(leaderboard_rows)}</div>'
            '</section>',
            unsafe_allow_html=True,
        )

    render_bottom_nav(current_active="profile")
