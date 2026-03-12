{
  "ruling_id": null,              // official ruling number (e.g. "8807/24")
  "ruling_date": null,            // date the ruling was issued (DD.MM.YYYY)
  "issued_by": null,              // authority that issued the ruling
  "tax_officer": null,            // name of the tax officer who signed
  "language": "he",               // language of the source document
  "subject": null,                // short title of the ruling
  "law_sections": [],             // statutory sections cited (e.g. ["16א"])
  "taxpayer_profile": null,       // description of the taxpayer (e.g. "שותפות מוגבלת (LP) במדינת איי קיימן")
  "parties_count": null,          // number of distinct legal entities
  "parties": [                    // list of all parties
    {
      "entity_name": null,        // full legal name
      "entity_type": null,        // LP, Ltd., Corp., etc..
      "registration_number": null, // registration number (if any)
      "country_of_incorporation": null, // country where the entity is incorporated
      "role": null,               // "קרן", "שותף כללי", "מנהל קרן", "משקיע", "יועץ", "תאגיד ביניים" ...
      "share_percentage": null,    // % of ownership (if known)
      "beneficial_owner": false,  // true if the entity is the beneficial owner
      "nationality": null,        // "ISR" for Israeli, otherwise country code or free text
      "activity_type": null,      // main economic activity (e.g. "Software")
      "occupation": null          // profession of a natural-person (e.g. "עו"ד", "רואה חשבון")
    }
    // repeat for each party
  ],
  "transaction": {                // only when the transaction itself is a fact
    "value": null,                // monetary amount (numeric)
    "description": null           // free-text description of the transaction
  },
  "tax_details": {                // high-level tax information
    "tax_law_sections": [],       // duplicate of law_sections (kept for convenience)
    "deductible_items": [],       // expense types that are deductible (e.g. "דמי תיווך")
    "obligations": []             // filing / payment obligations (e.g. "הגשת דוחות שנתיים")
  },
  "compliance": {                 // minimal compliance data
    "reporting_requirements": [], // e.g. ["דוח שנתי לפקיד שומה"]
    "audit_requirements": []      // e.g. ["ביקורת רואה חשבון שנתית"]
  },
  "conditions": [],               // explicit conditions the taxpayer must satisfy
  "tax_years_relevant": [],       // tax years the ruling applies to
  "international_dimension": false, // true if foreign parties or currencies appear
  "key_principle": null,          // one-sentence summary of the legal principle
  "facts_summary": null,          // 3-5 sentence overview of the factual background
  "facts": [                      // each fact can be any event, transaction, etc.
    {
      "description": null,        // free-text description of the fact
      "nationality": null,        // nationality of the subject (if relevant)
      "activity_type": null,      // activity type of the subject (if relevant)
      "occupation": null          // profession of a natural-person subject (if relevant)
    }
    // repeat for each fact
  ],
  "ruling_summary": null,         // short (2-3 sentence) summary of the decision
  "attachments": []               // list of attached files (if any)
}