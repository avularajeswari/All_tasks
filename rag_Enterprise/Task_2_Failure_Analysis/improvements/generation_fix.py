from langchain_core.prompts import ChatPromptTemplate


def improved_generate_answer(question, contexts, llm):

    context_text = "\n\n".join(
        document.page_content
        for document in contexts
    )

    prompt = ChatPromptTemplate.from_template(
        """
        You are a precise enterprise document assistant.

        Instructions:
        1. Answer the user's question directly.
        2. Use only facts explicitly stated in the context.
        3. Keep the answer short and specific.
        4. Do not include unrelated information.
        5. Do not guess or invent facts.
        6. If the answer is not available in the context,
           respond: "The information is not available."

        Context:
        {context}

        Question:
        {question}

        Give only the answer:
        """
    )

    chain = prompt | llm

    response = chain.invoke({
        "context": context_text,
        "question": question
    })

    return response.content.strip()