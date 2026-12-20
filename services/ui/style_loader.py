import os
import streamlit as st
import streamlit.components.v1 as components
import base64


def load_css(file_path):
    if os.path.exists(file_path):
        with open(file_path, encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


def inject_local_font(font_path, font_name):
    if not os.path.exists(font_path):
        return

    with open(font_path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode()

    ext = os.path.splitext(font_path)[1].lstrip(".")
    fmt = {"otf": "opentype"}.get(ext, ext)
    mime = {"otf": "font/otf"}.get(ext, f"font/{ext}")

    st.markdown(f"""
        <style>
        @font-face {{
            font-family: '{font_name}';
            src: url('data:{mime};base64,{encoded}') format('{fmt}');
            font-weight: 100 900;
            font-style: normal;
        }}
        </style>
    """, unsafe_allow_html=True)


def inject_webrtc_styles():
    from pathlib import Path
    font_path = str(Path(__file__).resolve().parent.parent.parent / "static" / "AdobeClean.otf")
    font_face_css = ""

    if os.path.exists(font_path):
        with open(font_path, "rb") as font_file:
            encoded_font = base64.b64encode(font_file.read()).decode()
        font_face_css = f"""
            @font-face {{
                font-family: 'AdobeClean';
                src: url('data:font/otf;base64,{encoded_font}') format('opentype');
                font-weight: 100 900;
                font-style: normal;
            }}
        """

    components.html(
        f"""
        <script>
        (function patchWebRTCStyles() {{
            function injectIntoIframe(iframe) {{
                try {{
                    const doc = iframe.contentDocument || iframe.contentWindow.document;
                    if (!doc || !doc.head) return;
                    const existing = doc.head.querySelector('#webrtc-custom-styles');
                    if (existing) existing.remove();
                    const style = doc.createElement('style');
                    style.id = 'webrtc-custom-styles';
                    style.textContent = `
                        @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@600;700&display=swap');
                        {font_face_css}
                        body {{
                            background: #121216 !important;
                            margin: 0 !important;
                            color: #f6f3ed !important;
                        }}
                        video {{
                            border: 1px solid rgba(255, 107, 74, 0.42) !important;
                            background: #0b0b0d !important;
                            display: block !important;
                            width: 100% !important;
                        }}
                        .MuiButtonBase-root,
                        .MuiButton-root,
                        .MuiButton-contained,
                        .MuiButton-text {{
                            border-radius: 0 !important;
                            clip-path: polygon(0 0, calc(100% - 8px) 0, 100% 8px, 100% 100%, 8px 100%, 0 calc(100% - 8px)) !important;
                            font-family: 'IBM Plex Mono', 'AdobeClean', monospace !important;
                            font-weight: 700 !important;
                            font-size: 0.78rem !important;
                            letter-spacing: 0.1em !important;
                            text-transform: uppercase !important;
                            background: linear-gradient(135deg, #e84b2c, #ff8552) !important;
                            color: #fffaf5 !important;
                            box-shadow: 0 0 22px rgba(255, 107, 74, 0.34) !important;
                            padding: 7px 16px !important;
                        }}
                        .MuiButton-outlined {{
                            background: #1c1b20 !important;
                            color: #f6f3ed !important;
                            border: 1px solid rgba(246, 243, 237, 0.18) !important;
                            box-shadow: none !important;
                        }}
                    `;
                    doc.head.appendChild(style);
                }} catch (e) {{
                    console.warn('[patcher] could not inject:', e);
                }}
            }}

            function findAndPatch() {{
                const parentDoc = window.parent.document;
                const iframes = parentDoc.querySelectorAll('iframe');
                iframes.forEach(iframe => {{
                    if (iframe.src && iframe.src.includes('webrtc')) {{
                        if (iframe.contentDocument && iframe.contentDocument.readyState === 'complete') {{
                            injectIntoIframe(iframe);
                        }} else {{
                            iframe.addEventListener('load', () => injectIntoIframe(iframe));
                        }}
                    }}
                }});
            }}

            findAndPatch();
            setTimeout(findAndPatch, 400);
        }})();
        </script>
        """,
        height=0,
    )
