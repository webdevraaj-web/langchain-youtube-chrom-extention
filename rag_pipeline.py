from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_groq import ChatGroq
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import PromptTemplate
from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled
from langchain_huggingface import HuggingFaceEmbeddings
import os
from dotenv import load_dotenv
from langchain_core.runnables import RunnableLambda, RunnableParallel, RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

load_dotenv()

def get_summary(video_id,query):

    # step 1 indexing:

    try:
        api = YouTubeTranscriptApi()
        transcript_list = api.fetch(video_id, languages=['en', 'hi'])
        transcript = " ".join(chunk.text for chunk in transcript_list)
    except TranscriptsDisabled:
        return "Transcript not available for this video"

    # text splitting
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=100
    )

    chunks = splitter.create_documents([transcript])

    # embeddings
    embedding = HuggingFaceEmbeddings(
        model_name="embedingHF/fine_tuned_bilingual_model_v2",
    )

    vector_store = FAISS.from_documents(chunks, embedding)

    # retrieval
    retriever = vector_store.as_retriever(
        search_type="mmr",
        search_kwargs={"k": 6}
    )

    # model
    GROQ_KEY = os.getenv('GROQ_API_KEY')
    model = ChatGroq(
        model="llama-3.3-70b-versatile",
        api_key=GROQ_KEY
    )

    prompt = PromptTemplate(
        template='''
        you are a helpful assistant.
        answr only the provided transcript content,
        if the context is insufficient just say you dont know
        {context}
        question:{question}
        ''',
        input_variables=['context', 'question']
    )

    def format_docx(retriever_doc):
        content_text = "\n\n".join(i.page_content for i in retriever_doc)
        return content_text

    runable_parallel = RunnableParallel({
        'context': retriever | RunnableLambda(format_docx),
        'question': RunnablePassthrough()
    })

    parser = StrOutputParser()

    final_chain = runable_parallel | prompt | model | parser

    # query
    # query = 'Give me a short summary and final conclusion of this video'

    result = final_chain.invoke(query)

    return result