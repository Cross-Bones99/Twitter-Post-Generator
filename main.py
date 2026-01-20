import streamlit as st
from fewshot import FewShotPosts
from post_generator import generate_post


def main():
    st.title("Twitter post Generator")

    col1,col2,col3=st.columns(3)
    fs=FewShotPosts()

    with col1:
        selected_tag=st.selectbox("Title",options=fs.get_tags())


    with col2:
        selected_language=st.selectbox("Language",options=["English","Hindi","Hinglish"])

    with col3:
        # Dropdown for Length
        selected_length = st.selectbox("Length", options=["Short", "Medium", "Long"])


    if st.button("Generate"):
        post = generate_post(selected_tag, selected_language, selected_length)
        st.write(post)    


if __name__ == "__main__":
    main()        