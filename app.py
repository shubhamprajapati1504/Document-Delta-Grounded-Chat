"""Run with: python -m streamlit run app.py"""
import tempfile
from pathlib import Path
import streamlit as st
from src.cli import documents
from src.delta.engine import compute_delta
from src.delta.report import write_report
from src.chat.index import Index
from src.chat.answer import answer
from src.chat.llm import gemini_from_env
from src.config import settings

st.set_page_config(page_title='Document Delta & Grounded Chat', page_icon='△', layout='wide')
st.markdown('''<style>
    .block-container {max-width: 1100px; padding-top: 2rem;}
    [data-testid="stSidebar"] {background: #111827;}
    [data-testid="stSidebar"] * {color: #f9fafb;}
    .delta-label {color:#6b7280; font-size:.85rem;}
</style>''', unsafe_allow_html=True)

if 'messages' not in st.session_state: st.session_state.messages=[]
if 'index' not in st.session_state: st.session_state.index=None
if 'use_gemini' not in st.session_state: st.session_state.use_gemini=False

with st.sidebar:
    st.title('△ Document Delta')
    st.caption('Compare two revisions, then chat with cited evidence.')
    base_upload=st.file_uploader('Base revision · PID A',type='pdf',key='base')
    revised_upload=st.file_uploader('Revised revision · PID B',type='pdf',key='revised')
    scanned=st.toggle('Scanned PDFs (OCR)',help='Enable only when the PDFs are image scans without selectable text. It uses Tesseract OCR, which is slower and may be less accurate than native PDF text extraction.')
    compare=st.button('Compare revisions',type='primary',use_container_width=True,disabled=not(base_upload and revised_upload))
    if st.session_state.index:
        st.divider()
        st.caption('Chat mode')
        if gemini_from_env():
            st.toggle('Use Gemini for answer wording', key='use_gemini',
                      help='Optional. Deterministic mode makes no API call and answers only from retrieved evidence.')
        st.write('Gemini (optional)' if st.session_state.use_gemini else 'Deterministic grounded mode')
        if st.button('New conversation',use_container_width=True): st.session_state.messages=[]; st.rerun()

if compare:
    with st.spinner('Ingesting, aligning, and generating delta…'):
        root=Path(tempfile.mkdtemp(prefix='delta-ui-')); base_path=root/'base.pdf'; revised_path=root/'revised.pdf'
        base_path.write_bytes(base_upload.getvalue()); revised_path.write_bytes(revised_upload.getvalue())
        base,revised=documents(str(base_path),str(revised_path),scanned)
        changes=compute_delta(base,revised,settings.similarity_threshold)
        write_report(changes,str(root),base.pid,revised.pid)
        st.session_state.index=Index(base,revised,changes)
        st.session_state.changes=changes
        st.session_state.report=(root/'delta_report.md').read_text(encoding='utf-8')
        st.session_state.messages=[]

st.title('Document Delta & Grounded Chat')
if not st.session_state.index:
    st.info('Upload a base and revised PDF in the sidebar, then select **Compare revisions**.')
    st.stop()

changes=st.session_state.changes
counts={k:sum(c.change_type==k for c in changes) for k in ('added','removed','modified','moved')}
cols=st.columns(4)
for col,(kind,count) in zip(cols,counts.items()): col.metric(kind.title(),count)
with st.expander('View structured delta report'):
    st.markdown(st.session_state.report)

for message in st.session_state.messages:
    with st.chat_message(message['role']):
        st.markdown(message['content'])
        if message.get('citations'): st.caption(' · '.join(message['citations']))

question=st.chat_input('Ask about the base, revised, or what changed…')
if question:
    st.session_state.messages.append({'role':'user','content':question})
    with st.chat_message('user'): st.markdown(question)
    with st.chat_message('assistant'):
        with st.spinner('Retrieving cited evidence…'):
            llm=gemini_from_env() if st.session_state.use_gemini else None
            result=answer(st.session_state.index,question,llm,st.session_state.messages[:-1])
        st.markdown(result['answer']); st.caption(' · '.join(result['citations']))
        if result.get('llm_error'):
            st.info('Gemini output was not used, so a deterministic grounded response was used.')
            st.caption(f"Reason: {result['llm_error']}")
    st.session_state.messages.append({'role':'assistant','content':result['answer'],'citations':result['citations']})
