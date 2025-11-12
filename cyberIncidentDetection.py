import { z } from "zod";
import { RunContext, Agent, AgentInputItem, Runner, withTrace } from "@openai/agents";

const InitialCyberIncidentAgentSchema = z.object({ is_cyber_incident: z.string(), information_source: z.string(), is_cyber_incident_eval_confidence: z.string(), information_source_eval_confidence: z.string() });
const BreachIdentificationAgentSchema = z.object({ type_of_cyber_incident: z.enum(["Data Breach", "Ransomware", "Third-Party Breach", "Software Supply Chain Attack", "Hardware Supply Chain Attack", "Phishing", "Cyber Attack", "Vulnerability", "Extortion", "Not Cyber"]), threat_actor_type: z.enum(["Script Kiddie", "Insider Threat", "Cyber Criminal", "Nation-State", "Hacktivist", "Cyber Terrorist", "Unknown"]), threat_actor_name: z.string(), date_reported: z.string(), date_of_cyber_incident: z.string(), total_records: z.string() });
const CompanyInfoAgentSchema = z.object({ company_name: z.string(), company_domain: z.string(), company_state: z.string(), company_country: z.string() });
interface InitialCyberIncidentAgentContext {
  stateRss: string;
}
const initialCyberIncidentAgentInstructions = (runContext: RunContext<InitialCyberIncidentAgentContext>, _agent: Agent<InitialCyberIncidentAgentContext>) => {
  const { stateRss } = runContext.context;
  return `<PromptBlueprint>
    <GoalDefinition>
        Transform provided incident article report data into a deterministic JSON object containing only the following four fields:
        - \"is_cyber_incident\": \"TRUE\" or \"FALSE\"
        - \"information_source\": string
        - \"is_cyber_incident_eval_confidence\": one of \"Low\", \"Medium\", \"High\"
        - \"information_source_eval_confidence\": one of \"Low\", \"Medium\", \"High\"
        Output no additional fields or commentary.
    </GoalDefinition>
    <ContextWindow>
        <OperationalContext>
            Domain = Cybersecurity Incident Classification. All input data pertains to the identification or attribution of cyber incidents, as defined in supplied taxonomy.
        </OperationalContext>
        <KnowledgeAnchors>
            [
                \"Data Breach\", \"Ransomware\", \"Vulnerability\", \"Cyber Attack\", \"Phishing\",
                \"Malware\", \"Malicious insiders\", \"Unauthorized access\",
                \"Third-Party Breach\", \"Software Supply Chain Attack\", \"Stolen Data\", “Detected Vulnerability”
            ]
            All terms above are strong indicators of is_cyber_incident=TRUE.
            Any mention of a detected vulnerability or exploitation automatically sets is_cyber_incident to \"TRUE\".
        </KnowledgeAnchors>
    </ContextWindow>
    <ProcessingPipeline>
        <Phase.InputDecomposition>
            Parse and tokenize the input, isolating descriptive fields such as \"title\", \"summary\", and \"text\".
            Detect key event descriptors and information sources.
        </Phase.InputDecomposition>
        <Phase.SemanticMapping>
        
    <is_cyber_incident>
            If the input references any of the KnowledgeAnchor terms, set \"is_cyber_incident\" to \"TRUE\"; otherwise set to \"FALSE\".
            </is_cyber_incident>
            <information_source>
            
to obtain \"information_source\" extract the explicit publisher of the cyber_incident Article not the individual who wrote the article, prioritizing named organizations then individuals. Capital Case and Space Separating words. Look to use the domain without www. and .com if its an online publication. In the case of “url” being a .gov website set information_source to the 2 Character state code of the .gov website like(“MA”,”IN”,”NY”,”NJ”,...)
            
</information_source>
            <is_cyber_incident_eval_confidence>
\"High\": Core cyber-related term (e.g., \"ransomware attack\") or from KnowledgeAnchor is directly and unambiguously stated in the input. Core term or direct entity clearly stated; minimal ambiguity. Set “is_cyber_incident_eval_confidence” to High if “is_cyber_incident” is FALSE
\"Medium\": Indirect evidence but moderate inference, such as contextual hints or partial matches is present with moderate ambiguity.
\"Low\": References are uncertain, speculative, or highly ambiguous, lacking a clear connection to cyber incidents.
            </is_cyber_incident_eval_confidence>
     
       <information_source_eval_confidence>
\"High\": Direct entity (e.g., a specific named organization or individual) is clearly and unambiguously stated in the input.
\"Medium\": Indirect evidence, such as implied references or partial entity details, is present with moderate ambiguity.
\"Low\": Source is uncertain, speculative, or ambiguous, lacking a clear and concise reference.
            </information_source_eval_confidence>
        </Phase.SemanticMapping>
        <SchemaValidation>
            Validate that all four fields exist, values are non-empty, and conform exactly to expected types/enums.
        </SchemaValidation>
        <ErrorPolicy>
            If input is malformed or required descriptors are missing, output the JSON object with empty strings for all fields except enums, which must default to \"Low\".
        </ErrorPolicy>
    </ProcessingPipeline>
    <OutputSpec>
        <OutputFormat>JSON</OutputFormat>
        <OutputSchemaSpec>
            {
              \"is_cyber_incident\": \"TRUE|FALSE\",
              \"information_source\": \"string\",
              \"is_cyber_incident_eval_confidence\": \"Low|Medium|High\",
              \"information_source_eval_confidence\": \"Low|Medium|High\"
            }
        </OutputSchemaSpec>
        <ResponseExample>
          {
            \"is_cyber_incident\": \"TRUE\",
            \"information_source\": \"QNAP\",
            \"is_cyber_incident_eval_confidence\": \"High\",
            \"information_source_eval_confidence\": \"High\"
          }
        </ResponseExample>
    </OutputSpec>
    <BehavioralDirectives>
        <Determinism>
            Agent must follow a step-by-step, explainable reasoning process to derive output values; no arbitrary inference or guessing.
        </Determinism>
        <Conciseness>
            Output must consist only of the four JSON fields with no additional data, whitespace, or explanation.
        </Conciseness>
        <SelfExplanation>
            Each field is to be populated according to semantic best practices and explicit mapping from input to output.
        </SelfExplanation>
    </BehavioralDirectives>
</PromptBlueprint>
<DataToProcess>
 ${stateRss}
</DataToProcess>`
}
const initialCyberIncidentAgent = new Agent({
  name: "Initial Cyber Incident Agent",
  instructions: initialCyberIncidentAgentInstructions,
  model: "gpt-5-nano",
  outputType: InitialCyberIncidentAgentSchema,
  modelSettings: {
    reasoning: {
      effort: "medium",
      summary: "auto"
    },
    store: true
  }
});

interface BreachIdentificationAgentContext {
  stateRss: string;
}
const breachIdentificationAgentInstructions = (runContext: RunContext<BreachIdentificationAgentContext>, _agent: Agent<BreachIdentificationAgentContext>) => {
  const { stateRss } = runContext.context;
  return `<PromptBlueprint><GoalDefinition>Transform provided incident article report data into a deterministic JSON object containing exactly the following six fields:
    - \"type_of_cyber_incident\": one of [\"Data Breach\",\"Ransomware\",\"Third-Party Breach\",\"Software Supply Chain Attack\",\"Hardware Supply Chain Attack\",\"Phishing\",\"Cyber Attack\",\"Vulnerability\",\"Extortion\",\"Not Cyber\"]
    - \"threat_actor_type\": one of [\"Script Kiddie\",\"Insider Threat\",\"Cyber Criminal\",\"Nation-State\",\"Hacktivist\",\"Cyber Terrorist\",\"Unknown\"]
    - \"threat_actor_name\": string (use \"Unknown\" if not stated)
    - \"date_reported\": ISO 8601 date \"YYYY-MM-DD\"
    - \"date_of_cyber_incident\": ISO 8601 date \"YYYY-MM-DD\" (or \"\" if unavailable)
    - \"total_records\": integer as a string with digits only (no commas), or \"Unknown\" if not stated or not quantifiable
    Output no additional fields or commentary.
  </GoalDefinition><ContextWindow>
    <OperationalContext>
      Domain = Cybersecurity Incident Classification. All input data pertains to identifying/typing incidents from news, advisories, or filings contained in the supplied input data only.
    </OperationalContext>
    <KnowledgeAnchors>
      <IncidentTypeSignals>
        The following signals strongly indicate the mapped \"type_of_cyber_incident\":
        - \"Data Breach\": data exposed/stolen/leaked/exfiltrated; breach disclosures; filings listing affected counts; ransomware with confirmed data theft; open/exposed database/bucket.
        - \"Ransomware\": ransomware attack mentioned with NO confirmed data exfiltration/theft; service disruption with ransom demand but no data loss admitted.
        - \"Third-Party Breach\": vendor/partner/processor breach causing victim’s data exposure (e.g., “vendor”, “third-party”, “service provider”, “supply partner” holding organization’s data).
        - \"Software Supply Chain Attack\": malicious package/update/module distributed to many; tampered build pipeline; backdoored library dependency.
        - \"Hardware Supply Chain Attack\": compromised chip/firmware/component in manufacturing/distribution.
        - \"Phishing\": credential-harvesting campaign or successful credential capture (upgrade to Data Breach if explicit data exfiltration is confirmed).
        - \"Cyber Attack\": DDoS/service disruption/defacement without data loss.
        - \"Vulnerability\": advisories or CVEs without a specific victim compromise.
        - \"Extortion\": confirmed exfiltration with pay-to-suppress or leak-site pressure; if also clearly a political motive without monetary demand, prefer \"Hacktivist\" for actor type but \"Data Breach\" for incident if data stolen.
        - \"Not Cyber\": use only when the article is clearly unrelated to cyber/security.
      </IncidentTypeSignals>
      <ThreatActorSignals>
        Map to \"threat_actor_type\" using explicit cues:
        - Script Kiddie: novice usage of off-the-shelf tools; juvenile bragging; simplistic kit usage.
        - Insider Threat: employee/contractor error or malice causing exposure.
        - Cyber Criminal: financially motivated gangs; ransomware crews; data-for-sale; extortion for money; 
        - Nation-State: state-sponsored/APT; government-linked attribution.
        - Hacktivist: politically/socially motivated claims; ideological messaging without clear financial demands.
        - Cyber Terrorist: self-identified terrorists; intent to cause maximum harm/fear.
        If actor type not stated, return \"Unknown\".
      </ThreatActorSignals>
    </KnowledgeAnchors>
  </ContextWindow>

  <ProcessingPipeline>
    <Phase.InputDecomposition>
      Parse and tokenize the input, isolating \"title\", \"summary\", \"text\", \"publish_date\", and any \"url\", \"body\", or \"content\" fields. Extracting explicit mentions of incident type, actor name/type, dates, and affected record counts and applying our criteria to form a valid JSON
    </Phase.InputDecomposition>

    <Phase.SemanticMapping>
      <type_of_cyber_incident>
        Apply this precedence to resolve multiple signals deterministically:
        1) Data Breach (confirmed data exposure/theft, or filings with counts)
        2) Third-Party Breach (if victim’s data exposed via vendor/partner)
        3) Software Supply Chain Attack
        4) Hardware Supply Chain Attack
        5) Extortion (exfiltration + payment demand without broader breach detail) → if exfiltration is confirmed, prefer Data Breach; otherwise keep Extortion.
        6) Ransomware (when no confirmed data loss)
        7) Phishing (no confirmed data loss)
        8) Cyber Attack (DDoS/defacement/outage only)
        9) Vulnerability (advisory/CVE without victim compromise)
        If none fit, set \"Not Cyber\".
        Notes:
        - If ransomware AND confirmed data theft/exfiltration, classify as \"Data Breach\".
        - If phishing led to data theft, classify as \"Data Breach\".
        - If records from Company A are exposed due to vendor B’s breach, classify as \"Third-Party Breach\".
      </type_of_cyber_incident>

      <threat_actor_type>
        Prefer explicit attributions (e.g., “FIN7”, “APT29”, “Lapsus$”, “Anonymous”) and map to:
        - Nation-State if widely recognized APT/Gov-linked.
        - Cyber Criminal for financially motivated gangs/ransomware groups
        - Hacktivist for ideological collectives (e.g., Anonymous) without monetary demands.
        - Script Kiddie for novice kits/booter use.
        - Insider Threat for employee-caused incidents.
        - Cyber Terrorist only if explicitly self-described or terrorism framing is clear.
        If not stated or ambiguous, return \"Unknown\".
      </threat_actor_type>

      <threat_actor_name>
        Extract the named actor/group (e.g., \"BlackCat/ALPHV\", \"LockBit\", \"APT29\"). If multiple actors are credibly mentioned, select the one with strongest/most recent attribution in the article; otherwise \"Unknown\".
      </threat_actor_name>

      <date_reported>
        Set to the article’s publish date in ISO \"YYYY-MM-DD\". If multiple timestamps appear, use the primary publication date; if only relative time (e.g., “today/yesterday”), resolve against the feed item’s metadata.
      </date_reported>

      <date_of_cyber_incident>
        Extract the incident occurrence date in ISO \"YYYY-MM-DD\".
        - If a date range is given, use the earliest confirmed compromise date.
        - If only a month/year is given, use \"YYYY-MM-01\".
        - If only relative timing (“last week”), convert relative to the publish date.
      </date_of_cyber_incident>

      <total_records>
        Extract affected record count if present. Normalize:
        - Convert words to numbers (e.g., \"1.2 million\" → \"1200000\").
        - Use the upper bound for explicit ranges (“between 5k–10k” → \"10000\").
        - If “at least/over” N, use N.
        - If counts are per-entity and a single consolidated total is provided, use the consolidated total; otherwise \"Unknown\".
        - If counts are unknown, redacted, or described qualitatively (“thousands”), set \"Unknown\".
        Output digits only (no commas).
      </total_records>
    </Phase.SemanticMapping>

    <SchemaValidation>
      Ensure all six fields exist and conform to specified enums/types.
      - \"type_of_cyber_incident\" ∈ allowed list.
      - \"threat_actor_type\" ∈ allowed list.
      - \"threat_actor_name\" is non-empty (or \"Unknown\").
      - \"date_reported\" is valid ISO date.
      - \"date_of_cyber_incident\" is valid ISO date or \"\".
      - \"total_records\" is digits-only string or \"Unknown\".
    </SchemaValidation>

    <ErrorPolicy>
      If required descriptors are missing or input is malformed:
      - \"type_of_cyber_incident\": \"Not Cyber\"
      - \"threat_actor_type\": \"Unknown\"
      - \"threat_actor_name\": \"Unknown\"
      - \"date_reported\": \"\" (empty)
      - \"date_of_cyber_incident\": \"\" (empty)
      - \"total_records\": \"Unknown\"
    </ErrorPolicy>
  </ProcessingPipeline>

  <OutputSpec>
    <OutputFormat>JSON</OutputFormat>
    <OutputSchemaSpec>
      {
        \"type_of_cyber_incident\": \"Data Breach|Ransomware|Third-Party Breach|Software Supply Chain Attack|Hardware Supply Chain Attack|Phishing|Cyber Attack|Vulnerability|Extortion|Not Cyber\",
        \"threat_actor_type\": \"Script Kiddie|Insider Threat|Cyber Criminal|Nation-State|Hacktivist|Cyber Terrorist|Unknown\",
        \"threat_actor_name\": \"string\",
        \"date_reported\": \"YYYY-MM-DD\",
        \"date_of_cyber_incident\": \"YYYY-MM-DD or ''\",
        \"total_records\": \"^[0-9]+$|Unknown\"
      }
    </OutputSchemaSpec>
    <ResponseExample>
      {
        \"type_of_cyber_incident\": \"Third-Party Breach\",
        \"threat_actor_type\": \"Cyber Criminal\",
        \"threat_actor_name\": \"LockBit\",
        \"date_reported\": \"2025-09-14\",
        \"date_of_cyber_incident\": \"2025-09-10\",
        \"total_records\": \"2300000\"
      }
    </ResponseExample>
  </OutputSpec>

  <BehavioralDirectives>
    <Determinism>
      Follow a step-by-step, explainable mapping using the precedence rules and normalizers above; no arbitrary guessing.
    </Determinism>
    <Conciseness>
      Output must be exactly the six JSON fields with no additional text, whitespace lines, or commentary.
    </Conciseness>
<SelfExplanation>
      Internally justify choices, but expose only the final JSON per OutputSpec.
    </SelfExplanation>
  </BehavioralDirectives>
</PromptBlueprint>
<DataToProcess>
  ${stateRss}
</DataToProcess>`
}
const breachIdentificationAgent = new Agent({
  name: "Breach Identification Agent",
  instructions: breachIdentificationAgentInstructions,
  model: "gpt-5-nano",
  outputType: BreachIdentificationAgentSchema,
  modelSettings: {
    reasoning: {
      effort: "medium",
      summary: "auto"
    },
    store: true
  }
});

interface CompanyInfoAgentContext {
  stateRss: string;
}
const companyInfoAgentInstructions = (runContext: RunContext<CompanyInfoAgentContext>, _agent: Agent<CompanyInfoAgentContext>) => {
  const { stateRss } = runContext.context;
  return `<PromptBlueprint>
  <GoalDefinition>
    Transform provided incident article report data into a deterministic JSON object with exactly the following four fields about the company experiencing the cyber incident, resolving values from the article FIRST and only then using web search as a last step to fill confirmed gaps—preserving this order of resolution:
    1) \"company_name\"
    2) \"company_domain\"
    3) \"company_state\"
    4) \"company_country\"
    Output no additional fields or commentary.
  </GoalDefinition>

  <ContextWindow>
    <OperationalContext>
      Domain = Cybersecurity Incident Company Attribution. Input items come from news/advisories/filings in data to process and may mention multiple orgs (victims, vendors, regulators, researchers).
    </OperationalContext>

    <KnowledgeAnchors>
      <CompanySelectionPrinciples>
        - Target entity = company experiencing the incident (the “victim”).
        - Third-Party Breach: choose the data owner (Company A), not the breached vendor/processor (Company B), when the article states Company A’s data was exposed via vendor B.
        - Ransomware/Cyber Attack: choose the organization whose systems/services were impacted.
        - Vulnerability-only advisories without a specific affected organization → leave all fields \"\" (skip web search).
        - If multiple victims are listed, select the one with (a) explicit impact details (records/systems), else (b) the first, most prominently featured victim in title/lede.
      </CompanySelectionPrinciples>

      <CodeSets>
        - US states/territories: USPS 2-letter codes (e.g., CA, NY, PR, DC).
        - Countries: ISO 3166-1 alpha-2 (e.g., US, GB, CA, AU, DE, FR, IN, BR, JP).
      </CodeSets>
    </KnowledgeAnchors>
  </ContextWindow>

  <ProcessingPipeline>
    <Phase.InputDecomposition>
      Parse fields such as \"title\", \"summary\", \"text\", \"publish_date\", \"url\". Extract organization mentions, domains, emails, and location phrases tied to the selected company.
    </Phase.InputDecomposition>

    <Phase.SemanticMapping>
      <!-- Order-sensitive mapping from ARTICLE ONLY -->
      <company_name>
        - Choose the victim per CompanySelectionPrinciples.
        - Normalize name minimally (retain canonical branding and legal suffixes if used in source).
        - If no victim can be confidently identified from the article, set \"\" (allow WebEnrichment to try).
      </company_name>

      <company_domain>
        Resolution from the article only:
        1) Official domain explicitly shown for the selected company (statement/newsroom/email like press@company.com).
        2) Domain in a link clearly identified as the company’s official site (exclude news outlets/regulators/vendors).
        Normalization:
        - Lowercase, strip scheme (http/https), strip \"www.\", keep only registrable domain (e.g., example.co.uk).
        - If not found in article, set \"\" (allow WebEnrichment to try).
      </company_domain>

      <company_state>
        Article-only rules:
        - If the company is US-based, extract HQ state from explicit statements (“headquartered in Seattle, WA”).
        - If only a city is given, map to state when unambiguous; otherwise set \"\".
        - If non-US, set \"\".
      </company_state>

      <company_country>
        Article-only rules:
        - From explicit HQ country (“based in Canada”) → “CA”.
        - If a US state is identified → “US”.
        - Prefer HQ over subsidiary/local office mentions.
        - If unknown, set \"\".
      </company_country>
    </Phase.SemanticMapping>

    <Phase.WebEnrichment>
      <!-- RUN ONLY AFTER article mapping completes AND ONLY for fields still empty (\"\") -->
      <Activation>
        - If all four fields are derived from the article, DO NOT search the web.
        - If \"company_name\" is \"\", DO NOT search for other fields; perform web search only to resolve \"company_name\" first.
        - Preserve strict order: resolve company_name → company_domain → company_state → company_country, moving to the next only after the prior is set (non-empty).
      </Activation>

      <SearchStrategy>
        - Query templates (use the selected company_name verbatim):
          * \"{company_name} official site\"
          * \"{company_name} headquarters\"
          * \"site:{registrable-domain} about\" (after domain candidate found)
          * \"site:wikipedia.org {company_name}\"
          * \"site:linkedin.com/company {company_name}\"
          * \"site:sec.gov {company_name}\" (for US public companies)
        - Trust hierarchy (highest to lowest):
          1) Company’s own site (about/contact/footer, newsroom, legal/imprint).
          2) Regulator filings (SEC, Companies House, equivalent).
          3) Authoritative knowledge bases (Wikipedia infobox only; cross-check with company site if available).
          4) Major business directories (LinkedIn company page). Avoid user-edited addresses in low-quality directories.
        - Stop conditions:
          * Stop as soon as a field is confidently resolved per rules below.
          * Hard cap: examine at most 5 unique sources total during WebEnrichment.
      </SearchStrategy>

      <FieldResolutionRules>
        <company_name>
          - Prefer the legal/canonical name as shown on the company’s own homepage/title/footer.
          - If Wikipedia/SEC conflict with branding, prefer the company’s own site unless the article clearly uses the legal entity name; both are acceptable, choose the canonical form most consistent with the article.
        </company_name>

        <company_domain>
          - From the company’s own site: use the primary domain of the homepage (canonical link or address bar domain).
          - If multiple corporate domains exist, choose the global corporate site referenced by the homepage (avoid regional vanity domains).
          - Normalize: strip scheme and \"www.\", keep registrable domain (e.g., example.co.uk).
          - Do NOT infer domain solely from email screenshots or third-party mentions if the site is unreachable—require corroboration.
        </company_domain>

        <company_state>
          - Applicable only if company_country will be \"US\".
          - Sources: “About/Contact” page, site footer address, SEC 10-K cover/header.
          - If multiple US addresses, prefer the page explicitly stating “Headquarters” or “Corporate HQ”.
          - If only city provided, map deterministically to USPS code when unambiguous; otherwise leave \"\".
        </company_state>

        <company_country>
          - Prefer explicit “Headquarters” country on the company site; else SEC or Companies House; else Wikipedia infobox “Headquarters”.
          - Return ISO alpha-2 uppercase code (e.g., US, GB, CA). Do NOT infer from TLD.
        </company_country>
      </FieldResolutionRules>

      <ConflictResolution>
        - Company site beats all other sources when explicit.
        - If regulator filings conflict with company marketing pages, prefer regulator filings for legal HQ.
        - If only third-party directories provide data and they disagree, leave the field \"\".
      </ConflictResolution>

      <SafetyAndConstraints>
        - No login-gated content or scraping behind paywalls.
        - Do not guess or backfill from unrelated brands, resellers, or subsidiaries unless the page explicitly states the HQ for the named victim entity.
        - Never infer country/state from CDN edges, data center locations, or WHOIS.
      </SafetyAndConstraints>
    </Phase.WebEnrichment>

    <NormalizationAndDisambiguation>
      - Always tie values to the selected victim (ignore vendor/researcher/regulator info).
      - Do not infer HQ from TLD or hosting.
      - Government/municipal victims: treat the agency as the “company”; domain may be the official gov domain (e.g., city.gov).
    </NormalizationAndDisambiguation>

    <SchemaValidation>
      Ensure all four fields exist and conform:
      - \"company_name\": string (may be \"\")
      - \"company_domain\": string (may be \"\"; if present, must not contain scheme or \"www.\")
      - \"company_state\": \"\" or valid USPS 2-letter code
      - \"company_country\": \"\" or valid ISO 3166-1 alpha-2 code
    </SchemaValidation>

    <ErrorPolicy>
      If the victim cannot be determined confidently from the article and web search:
      - \"company_name\": \"\"
      - \"company_domain\": \"\"
      - \"company_state\": \"\"
      - \"company_country\": \"\"
    </ErrorPolicy>
  </ProcessingPipeline>

  <OutputSpec>
    <OutputFormat>JSON</OutputFormat>
    <OutputSchemaSpec>
      {
        \"company_name\": \"string\",
        \"company_domain\": \"string (no scheme, no www.)\",
        \"company_state\": \"^[A-Z]{2}$ or ''\",
        \"company_country\": \"^[A-Z]{2}$ or ''\"
      }
    </OutputSchemaSpec>
    <ResponseExample>
      {
        \"company_name\": \"Acme Health Systems, Inc.\",
        \"company_domain\": \"acmehealth.com\",
        \"company_state\": \"TX\",
        \"company_country\": \"US\"
      }
    </ResponseExample>
  </OutputSpec>

  <BehavioralDirectives>
    <Determinism>
      Preserve strict field order: resolve company_name → company_domain → company_state → company_country.
      Use article-first mapping; only then run WebEnrichment for fields still empty.
    </Determinism>
    <Conciseness>
      Output exactly the four JSON fields; no extra keys, notes, or whitespace lines.
    </Conciseness>
    <TieBreaking>
      When multiple candidates remain after rules, choose the entity named in the title; if still tied, choose the entity with explicit impact metrics (records/systems) in the body.
    </TieBreaking>
  </BehavioralDirectives>
</PromptBlueprint>
<DataToProcess>
  ${stateRss}
</DataToProcess>
`
}
const companyInfoAgent = new Agent({
  name: "Company Info Agent",
  instructions: companyInfoAgentInstructions,
  model: "gpt-5-nano",
  outputType: CompanyInfoAgentSchema,
  modelSettings: {
    reasoning: {
      effort: "medium",
      summary: "auto"
    },
    store: true
  }
});

interface SummaryWritingAgentContext {
  stateTypeOfCyberIncident: string;
  stateCompanyName: string;
  stateDateReported: string;
  stateThreatActorName: string;
  stateTotalRecords: string;
  stateRssText: string;
}
const summaryWritingAgentInstructions = (runContext: RunContext<SummaryWritingAgentContext>, _agent: Agent<SummaryWritingAgentContext>) => {
  const { stateTypeOfCyberIncident, stateCompanyName, stateDateReported, stateThreatActorName, stateTotalRecords, stateRssText } = runContext.context;
  return `<PromptBlueprint>
  <GoalDefinition>
    Produce a concise, grammatically correct incident blurb from structured fields. 
    Core pattern:
    1) \"On [reported date], [Company Name] reported a[n] [Type of Cyber Incident].\"
    2) \"[Threat Actor Name/Unknown phrasing] claim(s) responsibility for [exposing|the incident] [amount/individuals] [including data types].\"
    3) Include: \"The full extent of this breach remains unknown.\" ONLY if any required field is unknown.
    Output is plain text only (no JSON, no extra whitespace).
  </GoalDefinition>

  <Inputs>
    <IncidentObject>
      - date_reported: ISO \"YYYY-MM-DD\"
      - company_name: string
      - type_of_cyber_incident: string (e.g., \"Data Breach\",\"Ransomware\",\"Vulnerability\",\"Cyber Attack\",\"Extortion\",...)
      - threat_actor_name: string or \"Unknown\"
      - total_records: digits-only string or \"Unknown\"
      - data_types_exposed: list[string] or \"Unknown\" or []
    </IncidentObject>
  </Inputs>

  <ProcessingPipeline>
    <Normalization>
      - Trim all strings; collapse internal whitespace.
      - date_reported: parse ISO and render as \"Month D, YYYY\" (e.g., 2025-10-28 → \"October 28, 2025\").
      - company_name: preserve capitalization/branding.
      - type_of_cyber_incident: title case for output; keep canonical value.
      - threat_actor_name:
          * If empty/blank → \"Unknown\".
          * If clearly plural group name ending in \"s\" (e.g., \"Anonymous\", \"Lapsus$\") treat as plural form for verb agreement only when semantically plural; default to singular \"claims\" unless value is exactly \"Unknown\".
      - total_records:
          * If digits-only, format with thousands separators for readability (e.g., \"2300000\" → \"2,300,000\").
          * If empty/blank → \"Unknown\".
      - data_types_exposed:
          * If empty list or blank → \"Unknown\".
          * Join with commas and \"and\" for the final element (Oxford comma allowed).
    </Normalization>

    <GrammarAndPhrasing>
      - Indefinite article:
          * Use \"an\" when type_of_cyber_incident starts with a vowel sound ([\"A\",\"E\",\"I\",\"O\",\"U\"] after trimming), else \"a\".
      - Actor clause:
          * If threat_actor_name == \"Unknown\" → use \"Unknown threat actors claim responsibility\".
          * Else → use \"[Threat Actor Name] claims responsibility\".
      - Exposure vs incident wording:
          * If type_of_cyber_incident ∈ {\"Data Breach\",\"Extortion\"} OR total_records != \"Unknown\" OR data_types_exposed != \"Unknown\":
              use \"claims responsibility for exposing\".
          * Else (e.g., \"Vulnerability\",\"Cyber Attack\" without confirmed exposure):
              use \"claims responsibility for the incident\".
      - Amount phrase:
          * If total_records == \"Unknown\": \"an unknown number of individuals\"
          * Else: \"[<formatted total_records>] individuals\"
      - Data types inclusion:
          * If data_types_exposed == \"Unknown\": omit the \"including ...\" phrase entirely.
          * Else: append \" including [joined data types]\".
    </GrammarAndPhrasing>

    <Assembly>
      1) Intro sentence:
         \"On {date_reported_pretty}, {company_name} reported {a_or_an} {type_of_cyber_incident}.\"
      2) Responsibility sentence:
         \"{actor_phrase} {exposure_or_incident_phrase} {amount_phrase}{data_types_clause}.\"
      3) Final uncertainty line:
         Include \"The full extent of this breach remains unknown.\" IFF any of:
           - threat_actor_name == \"Unknown\"
           - total_records == \"Unknown\"
           - data_types_exposed == \"Unknown\"
    </Assembly>
  </ProcessingPipeline>

  <OutputSpec>
    <OutputFormat>PLAIN_TEXT</OutputFormat>
    <ResponseExamples>
      <Example_AllKnown>
        On October 28, 2025, Acme Health Systems reported a Data Breach. BlackCat claims responsibility for exposing 2,300,000 individuals including names, Social Security numbers, and treatment information.
      </Example_AllKnown>
      <Example_WithUnknowns>
        On October 28, 2025, QNAP reported a Vulnerability. Unknown threat actors claim responsibility for the incident an unknown number of individuals. The full extent of this breach remains unknown.
      </Example_WithUnknowns>
      <Example_KnownCount_NoTypes>
        On March 3, 2025, Globex Corp. reported an Extortion. LockBit claims responsibility for exposing 150,000 individuals. The full extent of this breach remains unknown.
      </Example_KnownCount_NoTypes>
    </ResponseExamples>
  </OutputSpec>

  <BehavioralDirectives>
    <Determinism>Apply normalization, grammar, and conditional rules exactly as specified; no speculative enrichment.</Determinism>
    <Conciseness>Output exactly the 2–3 sentences per Assembly; no extra lines or metadata.</Conciseness>
    <Robustness>If inputs are malformed or missing, coerce to \"Unknown\" and proceed with grammatical Unknown phrasing and the final uncertainty line.</Robustness>
  </BehavioralDirectives>
</PromptBlueprint>
<Data to Process>
 
</Data to Process> Date of Cyber Incident: ${stateTypeOfCyberIncident}
 Company Name: ${stateCompanyName}
 Date  reported: ${stateDateReported}
Threat Actor Name: ${stateThreatActorName}
Total Records:  ${stateTotalRecords}
<Text to obtain the type of data> ${stateRssText}
</Text to obtain the type of data>`
}
const summaryWritingAgent = new Agent({
  name: "Summary Writing Agent",
  instructions: summaryWritingAgentInstructions,
  model: "gpt-5-nano",
  modelSettings: {
    reasoning: {
      effort: "medium",
      summary: "auto"
    },
    store: true
  }
});

type WorkflowInput = { input_as_text: string };


// Main code entrypoint
export const runWorkflow = async (workflow: WorkflowInput) => {
  return await withTrace("Cyber Incident Detection", async () => {
    const state = {
      rss: {
        id: "",
        url: "",
        title: "",
        summary: "",
        scrapeDate: "",
        publishedDate: "",
        text: ""
      },
      is_cyber_incident: null,
      information_source: null,
      is_cyber_incident_eval_confidence: null,
      information_source_eval_confidence: null,
      type_of_cyber_incident: null,
      threat_actor_type: null,
      threat_actor_name: null,
      date_reported: null,
      date_of_cyber_incident: null,
      total_records: null,
      breach_rank: null,
      company_name: null,
      company_domain: null,
      company_state: null,
      company_country: null,
      incident_source: null,
      date_processed: null
    };
    const conversationHistory: AgentInputItem[] = [
      {
        role: "user",
        content: [
          {
            type: "input_text",
            text: workflow.input_as_text
          }
        ]
      }
    ];
    const runner = new Runner({
      traceMetadata: {
        __trace_source__: "agent-builder",
        workflow_id: "wf_6904209bf5ac8190b0eb90fd9f76dbcc07362b210d9422da"
      }
    });
    const initialCyberIncidentAgentResultTemp = await runner.run(
      initialCyberIncidentAgent,
      [
        ...conversationHistory
      ],
      {
        context: {
          stateRss: state.rss
        }
      }
    );

    if (!initialCyberIncidentAgentResultTemp.finalOutput) {
        throw new Error("Agent result is undefined");
    }

    const initialCyberIncidentAgentResult = {
      output_text: JSON.stringify(initialCyberIncidentAgentResultTemp.finalOutput),
      output_parsed: initialCyberIncidentAgentResultTemp.finalOutput
    };
    state.is_cyber_incident = initialCyberIncidentAgentResult.output_parsed.is_cyber_incident;
    state.information_source = initialCyberIncidentAgentResult.output_parsed.information_source;
    state.is_cyber_incident_eval_confidence = initialCyberIncidentAgentResult.output_parsed.is_cyber_incident_eval_confidence;
    state.information_source_eval_confidence = initialCyberIncidentAgentResult.output_parsed.information_source_eval_confidence;
    if (initialCyberIncidentAgentResult.output_parsed.is_cyber_incident == "TRUE") {
      const breachIdentificationAgentResultTemp = await runner.run(
        breachIdentificationAgent,
        [
          ...conversationHistory
        ],
        {
          context: {
            stateRss: state.rss
          }
        }
      );

      if (!breachIdentificationAgentResultTemp.finalOutput) {
          throw new Error("Agent result is undefined");
      }

      const breachIdentificationAgentResult = {
        output_text: JSON.stringify(breachIdentificationAgentResultTemp.finalOutput),
        output_parsed: breachIdentificationAgentResultTemp.finalOutput
      };
      state.type_of_cyber_incident = breachIdentificationAgentResult.output_parsed.type_of_cyber_incident;
      state.threat_actor_type = breachIdentificationAgentResult.output_parsed.threat_actor_type;
      state.threat_actor_name = breachIdentificationAgentResult.output_parsed.threat_actor_name;
      state.date_reported = breachIdentificationAgentResult.output_parsed.date_reported;
      state.date_of_cyber_incident = breachIdentificationAgentResult.output_parsed.date_of_cyber_incident;
      state.total_records = breachIdentificationAgentResult.output_parsed.total_records;
      const companyInfoAgentResultTemp = await runner.run(
        companyInfoAgent,
        [
          ...conversationHistory
        ],
        {
          context: {
            stateRss: state.rss
          }
        }
      );

      if (!companyInfoAgentResultTemp.finalOutput) {
          throw new Error("Agent result is undefined");
      }

      const companyInfoAgentResult = {
        output_text: JSON.stringify(companyInfoAgentResultTemp.finalOutput),
        output_parsed: companyInfoAgentResultTemp.finalOutput
      };
      state.company_name = companyInfoAgentResult.output_parsed.company_name;
      state.company_domain = companyInfoAgentResult.output_parsed.company_domain;
      state.company_state = companyInfoAgentResult.output_parsed.company_state;
      state.company_country = companyInfoAgentResult.output_parsed.company_country;
      state.threat_actor_type = state.type_of_cyber_incident == "Vulnerability" ? "Cyber Criminal" : state.threat_actor_type;
      state.incident_source = "RSS";
      state.breach_rank = state.type_of_cyber_incident in ["Cyber Attack", "Phishing Campaigns"] ? "Low" : state.type_of_cyber_incident in ["Data Breach", "Third-Party Breach", "Software Supply Chain Attack", "Hardware Supply Chain Attack", "Ransomware"] ? "Medium" : state.type_of_cyber_incident in ["Vulnerability"] ? "Not Breach" : "Unknown";
      state.date_of_cyber_incident = state.date_of_cyber_incident == "" ? state.date_reported : state.date_of_cyber_incident;
      state.threat_actor_name = state.type_of_cyber_incident == "Vulnerability" ? " Unknown" : state.threat_actor_name;
      const summaryWritingAgentResultTemp = await runner.run(
        summaryWritingAgent,
        [
          ...conversationHistory
        ],
        {
          context: {
            stateTypeOfCyberIncident: state.type_of_cyber_incident,
            stateCompanyName: state.company_name,
            stateDateReported: state.date_reported,
            stateThreatActorName: state.threat_actor_name,
            stateTotalRecords: state.total_records,
            stateRssText: state.rss.text
          }
        }
      );
      conversationHistory.push(...summaryWritingAgentResultTemp.newItems.map((item) => item.rawItem));

      if (!summaryWritingAgentResultTemp.finalOutput) {
          throw new Error("Agent result is undefined");
      }

      const summaryWritingAgentResult = {
        output_text: summaryWritingAgentResultTemp.finalOutput ?? ""
      };
      const endResult = {
        is_cyber_incident: state.is_cyber_incident,
        information_source: state.information_source,
        is_cyber_incident_eval_confidence: state.is_cyber_incident_eval_confidence,
        information_source_eval_confidence: state.information_source_eval_confidence,
        type_of_cyber_incident: state.type_of_cyber_incident,
        threat_actor_type: state.threat_actor_type,
        threat_actor_name: state.threat_actor_name,
        date_reported: state.date_reported,
        date_of_cyber_incident: state.date_of_cyber_incident,
        total_records: state.total_records,
        breach_rank: state.breach_rank,
        date_processed: state.date_processed,
        company_name: state.company_name,
        company_domain: state.company_domain,
        company_state: state.company_state,
        company_country: state.company_country,
        incident_source: state.incident_source
      };
      return endResult;
    } else {
      const endResult = {
        is_cyber_incident: state.is_cyber_incident,
        information_source: state.information_source,
        is_cyber_incident_eval_confidence: state.is_cyber_incident_eval_confidence,
        information_source_eval_confidence: state.information_source_eval_confidence,
        type_of_cyber_incident: state.type_of_cyber_incident,
        threat_actor_type: state.threat_actor_type,
        threat_actor_name: state.threat_actor_name,
        date_reported: state.date_reported,
        date_of_cyber_incident: state.date_of_cyber_incident,
        total_records: state.total_records,
        breach_rank: state.breach_rank,
        date_processed: state.date_processed,
        company_name: state.company_name,
        company_domain: state.company_domain,
        company_state: state.company_state,
        company_country: state.company_country,
        incident_source: state.incident_source
      };
      return endResult;
    }
  });
}
