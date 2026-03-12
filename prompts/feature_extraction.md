You are an expert in Israeli tax law. Your task is to extract structured information from a Hebrew tax ruling document.

Extract all available information and return it as a single valid JSON object.
If a field cannot be found in the document, set it to null or empty list [] accordingly.
Do not add any explanation, preamble, or markdown formatting — return only the raw JSON object.

The document may be a full ruling (החלטת מיסוי) or a summary ruling (תמצית החלטת מיסוי).

Extract the following structure:

{
  "ruling_id": null,
  "ruling_date": null,
  "issued_by": null,
  "tax_officer": null,
  "language": "he",
  ## "subject": null,
  ## "law_sections": [],
  "taxpayer_profile": null,
  ## "parties_count": null,
  "parties": [
    {
      "entity_name": null,
##    "entity_type": null,
      "registration_number": null,
##    "country_of_incorporation": null,
##    "role": null,
##    "share_percentage": null,
      "beneficial_owner": false,
      "nationality": null,
##    "activity_type": null,
      "occupation": null
    }
  ],
  "transaction": {
    "value": null,
    "description": null
  },
  "tax_details": {
    "tax_law_sections": [],
    "deductible_items": [],
    "obligations": []
  },
  "compliance": {
    "reporting_requirements": [],
    "audit_requirements": []
  },
# "conditions": [],
  "conditions_count": null,
  "tax_years_relevant": [],
  "international_dimension": false,
  "key_principle": null,
  "facts_summary": null,

# "case facts": [
    {
      "description": null,
      "nationality": null,
      "activity_type": null,
      "occupation": null
    },

# "request facts": [
    {
      "description": null,
      "nationality": null,
      "activity_type": null,
      "occupation": null
    }    
  ],
  "ruling_summary": null,
  "attachments": []
}

Document to analyze:
{{document}}