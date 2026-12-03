# Document Review and Extraction Quality Check

## 1. Summary

The corpus contains 20 Persian documents:

- 8 TXT files
- 10 PDF files
- 1 DOCX file
- 1 XLS file (HTML content, not a native Excel workbook)

All 20 documents were processed successfully by the pipeline.

### Current extraction totals

| Entity type | Extracted records |
|---|---:|
| Organisations | 29 |
| People | 16 |
| Dates | 79 |
| Amounts | 6 |
| Relations | 10 |
| **Total** | **140** |

These are raw extraction counts, not counts of unique entities.

The current pipeline uses rule-based extraction. Successful document processing does not mean every relevant entity was identified.

## 2. Document-by-document review

| Document | Actual content | Pipeline result | Known limitations |
|---|---|---:|---|
| doc_01.docx | Bond issuance notice involving several companies, financial institutions, and underwriters. Contains an amount, rental income rate, and bond duration. | 0 | Organisation roles and financial amounts were not captured by the current extractors. |
| doc_02.txt | Corporate notice for Brokerage Development Transactions Kian. Contains company identity, board members, and represented organisations. | 11 | Some organisation names and role relationships require further validation. |
| doc_03.xls | Financial statements containing balance sheet, income statement, cash flow, investments, and related-company tables. The file is HTML with an XLS extension. | 16 | Table structure is preserved by the parser, but financial values and multi-level headers are not yet fully interpreted. |
| doc_04.pdf | Material disclosure by Taban Farda Petrochemical Group concerning dividend income adjustments and related companies. | 3 | Relationships mentioned in the narrative should not automatically be interpreted as formal roles. |
| doc_05.txt | Corporate notice for Niroo Gostaran Parmida, including company identity and three board members. | 7 | Person-name formatting and titles need normalization in the database layer. |
| doc_06.pdf | Appointment notice for the CEO of Exir Pharmaceutical Distribution Company. | 1 | The person's name and national code were extracted; the OCR/layout and spelling should be checked against the original PDF. |
| doc_07.txt | Corporate notice concerning Brokerage Company Athel/Asl, auditors, and company identity. | 7 | The company name differs from doc_02 despite sharing the same national ID. This requires human review rather than automatic name-based merging. |
| doc_08.pdf | Scanned corporate notice for Tose'e Eghtesadi Aryan, including a capital increase and financial details. | 16 | Text extraction required Persian OCR. The user visually checked the company national ID and financial figures. Some OCR header dates and identifiers were unreliable. |
| doc_09.pdf | Board-member representative changes and appointments for Sarmayeh Gozari Kardan. | 2 | The table contains several people and represented organisations. RTL layout and text extraction reduce automatic coverage. |
| doc_10.txt | Corporate notice concerning Brokerage Company Athel/Asl and its auditors. | 5 | Organisation identity is detectable; the full set of roles and relationships is not represented by the current extractor. |
| doc_11.txt | Capital increase notice for Atieh-Andishan Mes Investment Company. | 7 | Capital figures and dates are present. No individual person is identified in the reviewed content. |
| doc_12.pdf | Follow-up material disclosure related to doc_04. | 3 | The relationship with the earlier disclosure should be retained as a document reference, not merged into the original document. |
| doc_13.pdf | Annual general meeting invitation for Brokerage Development Transactions Kian. | 4 | The document mainly contains meeting and company information; no individual person was identified. |
| doc_14.pdf | Board-member representative changes and appointments for Sarmayeh Gozari Kardan. | 2 | The user visually checked the relevant table. Automatic extraction still has limited coverage of its people and relationships. |
| doc_15.pdf | Extraordinary general meeting notice for Atieh-Andishan Mes Investment Company, including shareholders, representatives, and a proposed capital increase. | 7 | Shareholder percentages and meeting roles require structured extraction. Approval of a capital increase must not be confused with its final registration. |
| doc_16.pdf | CEO appointment notice for Taban Farda Petrochemical Group. | 1 | One person was identified. The company's national ID is not present in this document. |
| doc_17.pdf | Capital increase registration notice for Sarmayeh Gozari Kardan. | 3 | The user visually confirmed the previous, new, and increased capital figures. The cash contribution field is blank and must remain unknown, not zero. |
| doc_18.txt | Corporate notice for Sarmayeh Gozari Kardan, including company identity and two audit institutions. | 7 | Organisation names and identifiers were extracted; role coverage should be checked against the original notice. |
| doc_19.txt | Board-member appointments for Sarmayeh Gozari Kardan, including five people and their represented organisations. | 19 | Five explicit representation relationships were successfully extracted. |
| doc_20.txt | Board-member appointments for Atieh-Andishan Mes Investment Company, including five people and their represented organisations. | 19 | Five explicit representation relationships were successfully extracted after adding support for this document's different text layout. |

## 3. Known extraction errors and limitations

### Issue 1 — Organisation extraction from nested names

Some organisation names appear inside the names of larger institutions.

For example, the name of the National Iranian Copper Industries Company appears inside the name of a pension fund institution.

An early extraction pattern incorrectly identified the nested company as an independent organisation. The extractor was adjusted to remove nested matches sharing the same national ID.

**Cause:** Broad regular-expression matching without enough context.

### Issue 2 — Amount extraction misses

The amount extractor does not currently cover all financial formats.

Examples:

- doc_01 contains `25،000،000 میلیون ریال` and `23 درصد`, but the current extractor returns no amounts.
- doc_17 contains capital figures in OCR text with irregular spacing, so the current amount extractor does not reliably identify them.

The figures in doc_17 were visually checked against the PDF.

**Cause:** Persian/Arabic character variations, OCR spacing, and inconsistent number formatting.

### Issue 3 — OCR errors in document identifiers and dates

OCR produced incorrect characters in several fields of doc_08.pdf.

Three concrete extraction errors were identified and corrected after human verification against the high-resolution PDF:

1. **Organisation national ID**
   - Extracted: `۱۰۳۲۰۵۰61۷۹`
   - Corrected: `10320504669`

2. **Issue date**
   - Extracted: `۱6۰۰/۰۱/۲۹`
   - Corrected: `1400/01/29`

3. **Print date**
   - Extracted: `۱2۰۰/۰۳/۰6`
   - Corrected: `1400/02/04`

The original extracted values remain unchanged in `output/raw/doc_08.json`. The verified corrections are recorded separately in `corrections/doc_08.json`.

**Cause:** OCR misrecognition of digits in scanned Persian documents.

doc_14 also contains a complex right-to-left table. Its relevant rows were visually checked, but automatic extraction remains incomplete.




## 4. Important modelling decisions

1. Raw JSON preserves extracted values and source positions without merging or normalizing the original evidence.
2. Organisations are merged only when an explicit national ID is available and matches.
3. People are merged only when an explicit national code is available and matches.
4. Name similarity alone is not sufficient evidence for merging two entities.
5. Organisations without an identifiable national ID are retained separately rather than assigned guessed identifiers.
6. A person's board position and their representation of another organisation are conceptually different relationships.
7. Multiple roles must remain separate records.
8. An empty financial field is treated as unknown, not as zero.
9. Capital increase approval and final registration are separate events.
10. Dates and amounts retain their original source representation.

## 5. Relationship validation

The relation extractor supports two explicit text patterns:

- Representation organisation appears before the person's role.
- The person's role appears before the representation organisation.

Validation results:

| Document | Expected explicit representation relations | Extracted |
|---|---:|---:|
| doc_19.txt | 5 | 5 |
| doc_20.txt | 5 | 5 |
| **Total** | **10** | **10** |

A SQL query using `COUNT(DISTINCT organisation_id)` successfully identified Mansour Soltani as appearing in more than one organisation.

This is a successful test of the required cross-organisation query, but it does not prove complete relationship coverage across all 20 documents.

## 6. Processing limitations

- All 20 documents were processed by the pipeline.
- Some documents have zero or very few automatic extractions despite containing relevant information.
- The HTML-based financial document is parsed into tables, but a complete financial statement interpretation is not implemented.
- The current relation extractor covers explicit representation patterns, not every possible corporate relationship.
- Manual verification is still necessary for OCR-heavy documents and complex tables.

## 7. Overall assessment

The pipeline provides a reproducible extraction workflow with raw evidence, provenance, a SQLite database, and duplicate protection.

The current results demonstrate successful processing and a working cross-organisation relationship query.

The extraction coverage is not complete. Known limitations are documented rather than hidden, and further improvements should focus on financial amounts, table interpretation, OCR quality, and broader relationship patterns.
