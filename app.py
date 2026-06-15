import streamlit as st
from PIL import Image
import os
from ip_adapter_openpose import generate as generate_ip_adapter_openpose
from ip_adapter_inpainting import generate as generate_ip_adapter_inpainting

human_default = os.path.join(os.path.dirname(__file__), "humans/manken3.jpg")

def get_tryon_result(human_path, top_path, down_path):
    human_img = Image.open(human_path).convert("RGB").resize((512,768))
    # UPPER BODY 4 , LOWER BODY 6
    if top_path:
        segment_id = 4
        clothes_img = Image.open(top_path).convert("RGB").resize((512,768))
    elif down_path:
        segment_id = 6
        clothes_img = Image.open(down_path).convert("RGB").resize((512,768))
    else:
        return None

    img_openpose_gen = generate_ip_adapter_openpose(human_img, clothes_img)
    final_gen = generate_ip_adapter_inpainting(img_openpose_gen,
                                               human_img,
                                               clothes_img,
                                               segment_id)
    return final_gen

def main():
    st.markdown(
        """
        <div style="text-align:center;">
            <h1>Clothes Changer: SuperAppLabs Clothes Tryon Case Study</h1>
            <h4>v0.1</h4>
            <h5>Altay Avcı</h5>
        </div>
        """, unsafe_allow_html=True
    )

    st.markdown(
        """
        <div style="text-align:center; margin-bottom: 20px;">
            <h3>TOP OR BOTTOM. NOT BOTH</h3>
        </div>
        """, unsafe_allow_html=True
    )

    # Upload or choose images
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("TOP")
        top_file = st.file_uploader("Upload Top Image", type=['png', 'jpg', 'jpeg'], key="top")
        # Example tops
        st.markdown("**Example Tops:**")
        example_tops = [
            "clothes/1716342819_6_1_1.jpg",
            "clothes/5854302802_6_1_1.jpg",
            "clothes/7712410833_2_6_8.jpg",
            "clothes/7713340833_2_6_8.jpg",
            "clothes/kıyafet3.jpeg",
            "clothes/WhatsApp Image 2024-01-08 at 12.17.17.jpeg",
            "clothes/kıyafet1.jpg",
            "clothes/WhatsApp Image 2024-01-08 at 12.25.43.jpeg",
            "clothes/3992327611_6_1_1.jpg",
        ]
        for ex in example_tops:
            if st.button(f"Use {os.path.basename(ex)}", key=ex):
                top_file = open(os.path.join(os.path.dirname(__file__), ex), "rb")
                st.session_state.top_file = top_file

    with col2:
        st.subheader("DOWN")
        down_file = st.file_uploader("Upload Down Image", type=['png', 'jpg', 'jpeg'], key="down")
        # Example downs
        st.markdown("**Example Downs:**")
        example_downs = [
            "clothes/1538702400_6_1_1.jpg"
        ]
        for ex in example_downs:
            if st.button(f"Use {os.path.basename(ex)}", key=ex+"_down"):
                down_file = open(os.path.join(os.path.dirname(__file__), ex), "rb")
                st.session_state.down_file = down_file

    st.subheader("HUMAN")
    human_file = st.file_uploader("Upload Human Image", type=['png', 'jpg', 'jpeg'], key="human")

    # If no human uploaded, show default image
    if human_file is None:
        human_path = human_default
        human_img = Image.open(human_path)
        st.image(human_img, caption="Default Human Image", width=256)
    else:
        human_img = Image.open(human_file)
        st.image(human_img, caption="Uploaded Human Image", width=256)
        human_path = human_file

    # Prepare paths for processing
    top_path = None
    down_path = None

    if top_file:
        if hasattr(top_file, 'name'):  # uploaded file
            top_path = top_file
        elif isinstance(top_file, str):  # example file path as string
            top_path = os.path.join(os.path.dirname(__file__), top_file)

    if down_file:
        if hasattr(down_file, 'name'):
            down_path = down_file
        elif isinstance(down_file, str):
            down_path = os.path.join(os.path.dirname(__file__), down_file)

    # Run button
    if st.button("Run"):
        if (top_path is None and down_path is None) or human_path is None:
            st.error("Please upload a human image and either a top or a bottom clothing image (not both).")
        elif top_path and down_path:
            st.error("Please upload either a top or a bottom clothing image, not both.")
        else:
            with st.spinner("Generating try-on image..."):
                result_img = get_tryon_result(human_path, top_path, down_path)
                if result_img:
                    st.image(result_img, caption="Result", width=512)
                else:
                    st.error("Failed to generate try-on image. Please check your inputs.")

if __name__ == "__main__":
    main()
