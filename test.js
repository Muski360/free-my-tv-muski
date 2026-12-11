messages: [
    {
        role: 'system', content: `${DATA_RULES}\n\n${instruction}` +
            (jsonOnly ? `\n\nRetorne somente JSON válido conforme este esquema: ${JSON.stringify(schema)}` : '')
    },
    { role: 'user', content: data },
],