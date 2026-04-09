import streamlit as st
import boto3
import os

# --- Page Configuration ---
st.set_page_config(page_title="GCET Assistant", page_icon="🎓", layout="centered")

# Custom CSS to improve look
st.markdown("""
    <style>
    .main { background-color: #f5f7f9; }
    .stTextInput { margin-top: -20px; }
    </style>
    """, unsafe_allow_html=True)

# Configuration from Environment Variables (Recommended for GitHub)
# Use placeholders if not set locally
REGION = os.getenv("AWS_REGION", "eu-north-1")
KB_ID = os.getenv("BEDROCK_KB_ID", "YOUR_KNOWLEDGE_BASE_ID")
# Clean Inference Profile ARN (Removed Account ID)
MODEL_ARN = "arn:aws:bedrock:eu-north-1::foundation-model/amazon.nova-micro-v1:0"

client = boto3.client('bedrock-agent-runtime', region_name=REGION)

# --- Sidebar ---
with st.sidebar:
    st.image("https://www.galgotiasuniversity.edu.in/assets/images/logo.png", width=200)
    st.title("Settings & Info")
    st.info("This assistant uses AWS Bedrock to answer questions based on the official college prospectus.")
    st.write("---")
    st.caption("Developed during Internship with Innomatics Research Labs")

# --- Main UI ---
st.title("🎓 GCET Policy Assistant")
st.markdown("Ask anything about **admission, fees, or campus rules**.")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if query := st.chat_input("How can I help you today?"):
    st.session_state.messages.append({"role": "user", "content": query})
    with st.chat_message("user"):
        st.markdown(query)

    with st.chat_message("assistant"):
        with st.spinner("Analyzing Prospectus..."):
            try:
                response = client.retrieve_and_generate(
                    input={'text': query},
                    retrieveAndGenerateConfiguration={
                        'type': 'KNOWLEDGE_BASE',
                        'knowledgeBaseConfiguration': {
                            'knowledgeBaseId': KB_ID,
                            'modelArn': MODEL_ARN
                        }
                    }
                )

                answer = response['output']['text']
                st.markdown(answer)
                st.session_state.messages.append({"role": "assistant", "content": answer})

                with st.expander("📚 View Citations & Sources"):
                    citations = response.get('citations', [])
                    if not citations:
                        st.write("No direct citations found.")
                    for citation in citations:
                        for reference in citation.get('retrievedReferences', []):
                            s3_uri = reference.get('location', {}).get('s3Location', {}).get('uri', 'Unknown')
                            excerpt = reference.get('content', {}).get('text', '')
                            st.write(f"**Source:** `{s3_uri.split('/')[-1]}`")
                            st.caption(f"_{excerpt[:250]}..._")
                            st.divider()

            except Exception as e:
                st.error(f"Something went wrong. Please try again later.")
                # Log actual error to console for debugging, don't show to user on GitHub
                print(f"Error: {str(e)}")