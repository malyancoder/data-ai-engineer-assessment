# Understanding the Assessment

## What the files contain
The 20 Persian documents include corporate notices, board appointments, financial disclosures, shareholder information and an HTML-based financial report stored as XLS. Formats include TXT, PDF, DOCX and HTML.

## What I will extract
I will extract organisations, people, dates, amounts and explicit relationships. Each raw value will retain its original spelling, type, source filename and position. A separate SQLite layer will provide deduplicated entities and traceable relations.

## What I will leave aside
I will not infer missing identifiers, uncertain relationships or incomplete financial amounts. I will not merge entities based only on similar names. Unrelated or unprocessable content will be documented rather than guessed.

## Questions before starting
1. Should financial amounts be normalized to a common unit, or should only their original values and units be stored?
2. How should organisations with conflicting names but identical national IDs be handled?
3. Should relationships based on shareholder representation and board membership be modelled as separate relation types?
