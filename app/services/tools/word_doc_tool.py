get_word_doc_tool={
     "type": "function",
    "name": "get_word_doc",
    "description": (
        "Creates a Microsoft Word document containing "
        "the provided natural language content. "
        "Use this tool only when the user explicitly "
        "asks to create, generate, save, or export "
        "the weather result as a Word document."
        "If the user asks to generate a Word document "
        "without weather result, reject the user."

    ),
    "parameters": {
        "type": "object",
        "properties": {
            "content": {
                "type": "string",
                "description": (
                    "The complete natural language content "
                    "that should be written into the Word document."
                ),
            },
            "filename": {
                "type": "string",
                "description": (
                    "The filename for the Word document. "
                    "Must use the .docx extension."
                ),
            },
        },
        "required": [
            "content",
            "filename",
        ],
        "additionalProperties": False,
    },
    "strict": True,
}
