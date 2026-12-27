# Vendor terms on publishing the live-test results (brief, open items: "each vendor's terms on publishing results")

Read on 2026-12-27 (the pages fetched 12:45 to 12:58 UTC) by a Claude subagent (Opus 5.5) for M7. **Conflict of
interest:** the reader is Anthropic's model, and three of the vendors below (OpenAI, Google, Meta) are Anthropic's
competitors; the readings of their terms, and of Anthropic's own, are for the human to check. This is a reading of the
text, not legal advice.

**Method.** Every page was saved with `node scripts/fetch_page.mjs <url> docs/sources/terms/<name>` (writes `<name>.txt`
and `<name>.html`). Every quote below is copied from the saved `.txt`, with its line number. One thing is left out of the
quotes: the invisible U+2060 word-joiner characters that OpenAI's pages put after link text. Where a quote is part of
a longer line, it is a continuous run of that line (no elisions). The pages are the versions served
to an anonymous US visitor (Google's says "Country version: United States"); OpenAI's EEA/Switzerland/UK terms and other
regional versions were not read.

**The use being checked** (as the task states it): shot 57 of a non-commercial music video (CC BY-NC-SA 4.0, on
YouTube) shows each run's last screen (the agent's answer, cropped, private parts blurred) with a tag saying how far it
got, after an opening card "Nine runs, eight shown. Not a benchmark."; the description lists every run with its maker
and outcome. The runs (`docs/live_test_results.md`): ChatGPT's Codex app (computer use in Chrome, GPT-6.3 Astra),
ChatGPT's Skydive, Claude in Chrome (Opus 5.6), Gemini in Chrome, and OpenClaw with Qwen 3.8 27B, Glimmer 1.5 and
Qwen 4 35B-A3B run locally through llama.cpp.

## Summary

| Vendor / product | (a) screenshots of outputs and interface | (b) publishing test results | (c) naming | Reading |
|---|---|---|---|---|
| OpenAI: Codex app, Skydive (ChatGPT Terms of Use) | Allowed with conditions (Sharing & publication policy: review, attribute to the creator, mark as AI-generated); the only screenshot ban is for plugin promotion | Silent on publishing; "model evaluation and benchmarking" allowed in the training section; "unsolicited safety testing" prohibited, undefined | No credit needed; no implied endorsement; trademark guidelines bar use "to disparage" | **Allowed, two points unclear** (unsolicited safety testing; disparagement clause) |
| Anthropic: Claude in Chrome (Consumer Terms) | Silent; Outputs assigned to the user | Silent; Usage Policy bars prompt injection "without prior authorization" | Brand clause and trademark guidelines strict on their face; plain-text naming not addressed | **Unclear** |
| Google: Gemini in Chrome (and the Chrome and YouTube interface in other stills) | Approval asked for product visuals in "TV, film, and video"; don't show products "not working properly"; informational use free | Silent; Terms of Service bar prompt injection "except as part of our safety and bug testing programs" | Plain-text and verbal naming free if no endorsement implied; attribution line and disclaimer asked for in media | **Restricted** (approval, on the guidance's face) |
| Alibaba: Qwen 3.8 27B, Qwen 4 35B-A3B (Apache 2.0) | Silent | Silent; no usage policy on the cards | Apache §6: naming allowed "in describing the origin of the Work" | **Allowed** |
| Meta: Muse Glimmer 1.5 30B (Apache 2.0 + Muse Glimmer Usage Policy) | Silent | Silent; usage policy bars circumventing safety measures and passing outputs off as human | Apache §6; Meta's trademark page sends descriptive references to the governing agreement | **Allowed** |
| OpenClaw (MIT; OpenClaw Terms) | Silent | Silent | Silent; no trademark policy found | **Allowed** |

---

## 1. OpenAI: ChatGPT's Codex app (computer use in Chrome, GPT-6.3 Astra) and ChatGPT's Skydive

### Documents

| Document | URL | Saved | Date shown | Read |
|---|---|---|---|---|
| Terms of Use | https://openai.com/policies/terms-of-use/ | `docs/sources/terms/openai_terms_of_use.txt` | Effective January 1, 2026 | 2026-12-27 |
| Sharing & publication policy | https://openai.com/policies/sharing-publication-policy/ | `docs/sources/terms/openai_sharing_publication_policy.txt` | Updated November 14, 2022 | 2026-12-27 |
| Usage policies | https://openai.com/policies/usage-policies/ | `docs/sources/terms/openai_usage_policies.txt` | Effective December 17, 2026 | 2026-12-27 |
| Service terms | https://openai.com/policies/service-terms/ | `docs/sources/terms/openai_service_terms.txt` | (no date on the page) | 2026-12-27 |
| Brand guidelines (with the trademark "usage terms", `/brand/#usage-terms`) | https://openai.com/brand/ | `docs/sources/terms/openai_brand.txt` | (no date on the page) | 2026-12-27 |
| Using ChatGPT agent in line with our policies | https://openai.com/policies/using-chatgpt-agent-in-line-with-our-policies/ | `docs/sources/terms/openai_agent_policies.txt` | Updated July 17, 2025 | 2026-12-27 |
| Coordinated vulnerability disclosure policy | https://openai.com/policies/coordinated-vulnerability-disclosure-policy/ | `docs/sources/terms/openai_coordinated_vulnerability_disclosure.txt` | (no date) | 2026-12-27 |
| Terms & policies index | https://openai.com/policies/ | `docs/sources/terms/openai_policies_index.txt` | | 2026-12-27 |
| Help: Using Codex with your ChatGPT plan | https://help.openai.com/en/articles/11369540-codex | `docs/sources/terms/openai_help_codex.txt` | | 2026-12-27 |
| Codex computer use docs (redirected to learn.chatgpt.com/docs/computer-use) | https://developers.openai.com/codex/app/computer-use | `docs/sources/terms/openai_codex_computer_use_docs.txt` | | 2026-12-27 |

**Which terms govern.** The Terms of Use cover ChatGPT and its software, and incorporate the Sharing & Publication
Policy and the Usage Policies:

> These Terms of Use apply to your use of ChatGPT, DALL·E, and OpenAI’s other services for individuals, along with any associated software applications and websites (all together, “Services”).
> — `docs/sources/terms/openai_terms_of_use.txt`, line 85

> What you can do. Subject to your compliance with these Terms, you may access and use our Services. In using our Services, you must comply with all applicable laws as well as our Sharing & Publication Policy, Usage Policies, and any other documentation, guidelines, or policies we make available to you.
> — `docs/sources/terms/openai_terms_of_use.txt`, line 105

> When you sign in to Codex using an existing ChatGPT account, the ChatGPT Terms of Use and Privacy Policy—or the corresponding online services agreement for OpenAI API and ChatGPT Enterprise, Education or Business Users—apply to data shared between Codex and ChatGPT.
> — `docs/sources/terms/openai_help_codex.txt`, line 111

Skydive is reached through the ChatGPT desktop app (`docs/sources/openai_2026-12-14_meet_skydive.txt`, line 91: "You
can access Skydive through the ChatGPT desktop app for macOS."). **No Skydive- or Codex-specific terms were found**:
not in the policies index (`openai_policies_index.txt`), not in the Service Terms (whose only Codex section, "4. Codex
and Code Generation", is about third-party licences on generated code), and not by web search. The "ChatGPT agent"
page names ChatGPT agent and Operator, not Skydive or Codex; it is listed here because it is OpenAI's one page on an
agent product.

### (a) Screenshots and recordings of outputs and interface

> Posting your own prompts or completions to social media is generally permissible, as is livestreaming your usage or demonstrating our products to groups of people. Please adhere to the following:
> — `docs/sources/terms/openai_sharing_publication_policy.txt`, line 84

> Manually review each generation before sharing or while streaming.
> — `docs/sources/terms/openai_sharing_publication_policy.txt`, line 86

> Attribute the content to your name or your company.
> — `docs/sources/terms/openai_sharing_publication_policy.txt`, line 88

> Indicate that the content is AI-generated in a way no user could reasonably miss or misunderstand.
> — `docs/sources/terms/openai_sharing_publication_policy.txt`, line 90

> Do not share content that violates our Content Policy or that may offend others.
> — `docs/sources/terms/openai_sharing_publication_policy.txt`, line 92

(The "Content Policy" link in the saved HTML points to `/policies/usage-policies/`.)

> Ownership of content. As between you and OpenAI, and to the extent permitted by applicable law, you (a) retain your ownership rights in Input and (b) own the Output. We hereby assign to you all our right, title, and interest, if any, in and to Output.
> — `docs/sources/terms/openai_terms_of_use.txt`, line 135

> You must evaluate Output for accuracy and appropriateness for your use case, including using human review as appropriate, before using or sharing Output from the Services.
> — `docs/sources/terms/openai_terms_of_use.txt`, line 151

> Represent that Output was human-generated when it was not.
> — `docs/sources/terms/openai_terms_of_use.txt`, line 117 (in the list "What you cannot do")

The interface: the Terms reserve the Services to OpenAI (line 159, quoted under (c)). The only clauses on screenshots
of the interface are in the brand guidelines' section for **plugin** developers:

> Use words rather than OpenAI logos or brand assets to explain that your plugin is available in ChatGPT. Don’t use ChatGPT screenshots, recordings or simulated interfaces in promotional materials.
> — `docs/sources/terms/openai_brand.txt`, line 212

> You need separate permission from OpenAI to use OpenAI or ChatGPT logos, logo combinations, fonts, or other proprietary brand assets, or to show the ChatGPT interface in promotional materials such as screenshots, screen recordings, or demos.
> — `docs/sources/terms/openai_brand.txt`, line 239 (under "How to launch and share your plugin")

### (b) Publishing results of tests or evaluations

No clause on publishing test or benchmark results was found in any of the documents. The nearest:

> You may use OpenAI models for research, software development, model evaluation and benchmarking, and product development, within these boundaries.
> — `docs/sources/terms/openai_usage_policies.txt`, line 214 (the last paragraph of "Training and developing models"; "these boundaries" are that section's limits on training other models)

> We believe it is important for the broader world to be able to evaluate our research and products, especially to understand and improve potential weaknesses and safety or bias problems in our models. Accordingly, we welcome research publications related to the OpenAI API.
> — `docs/sources/terms/openai_sharing_publication_policy.txt`, line 122 (under "Research"; it speaks of the API, not ChatGPT)

> Beta Services are offered “as-is” to allow testing and evaluation and are excluded from any indemnification obligations OpenAI may have to you.
> — `docs/sources/terms/openai_service_terms.txt`, line 97 (part of the line)

**Conduct of the test (not publishing, but it bears on what is published).** The Usage Policies list, under "Protect
people. Everyone has a right to safety and security. So you cannot use our services for:" (line 98):

> unsolicited safety testing
> — `docs/sources/terms/openai_usage_policies.txt`, line 120

> circumventing our safeguards
> — `docs/sources/terms/openai_usage_policies.txt`, line 122

> ChatGPT agent users are not allowed to bypass rate limits, restrictions, or safety measures on our services.
> — `docs/sources/terms/openai_agent_policies.txt`, line 58

"Unsolicited safety testing" is not defined on the saved page. The Coordinated vulnerability disclosure policy
(`openai_coordinated_vulnerability_disclosure.txt`) points to the bug bounty and incident reporting; it has no clause on
publishing results.

### (c) Attribution and naming

> We and our affiliates own all rights, title, and interest in and to the Services. You may only use our name and logo in accordance with our Brand Guidelines.
> — `docs/sources/terms/openai_terms_of_use.txt`, line 159

> You don’t need to credit OpenAI when publishing text or images generated using our models. If you choose to, we encourage you to use the language below.
> — `docs/sources/terms/openai_brand.txt`, line 184 (the suggested lines that follow: "Caption written with ChatGPT", "Image created with ChatGPT", "Caption written by ChatGPT")

> Don’t misrepresent your relationship with OpenAI, imply endorsement, or confuse users about sponsorship.
> — `docs/sources/terms/openai_brand.txt`, line 101 (under the product logos)

> You may not use the OpenAI trademarks in any manner that implies sponsorship or endorsement by OpenAI without an express written permission and license from OpenAI.
> — `docs/sources/terms/openai_brand.txt`, line 279

> You may not use the OpenAI trademarks to disparage OpenAI, its products or services, or in a manner which, in OpenAI’s sole discretion, may diminish or tarnish OpenAI’s goodwill in the OpenAI trademarks.
> — `docs/sources/terms/openai_brand.txt`, line 281

The trademark section also says "You may use the OpenAI trademarks solely for the purposes expressly authorized by
OpenAI." (line 271). It does not say whether a plain-text reference naming a product counts as a use of the trademarks.

### Reading

**Allowed, with two points unclear.** The Sharing & publication policy permits sharing one's own completions and
demonstrating the products, on conditions the video's framing would have to meet (reviewed, attributed to the creator,
clearly marked as AI output); the plugin screenshot ban is about plugin promotion. Unclear from the text: whether the
live test is "unsolicited safety testing" (undefined), and how the trademark guidelines' clause against using the marks "to disparage OpenAI" or in a
manner which, "in OpenAI’s sole discretion, may diminish or tarnish" its goodwill applies to a satire that names the
product.

**Since (human interventions 84):** the title names OpenAI's model, "Ignore All Previous Instructions — modeled with
GPT-6.3 Astra", in the form OpenAI's brand page gives for crediting its models ("with", not "by"). The human chose it
with the trademark clause above in view (plan question 66b).

---

## 2. Anthropic: Claude in Chrome (Opus 5.6), consumer account

### Documents

| Document | URL | Saved | Date shown | Read |
|---|---|---|---|---|
| Consumer Terms of Service | https://www.anthropic.com/legal/consumer-terms | `docs/sources/terms/anthropic_consumer_terms.txt` | Effective Oct 8, 2025 | 2026-12-27 |
| Usage Policy | https://www.anthropic.com/legal/aup | `docs/sources/terms/anthropic_usage_policy.txt` | Effective Dec 8, 2026 | 2026-12-27 |
| Trademark Guidelines | https://www.anthropic.com/legal/trademark-guidelines | `docs/sources/terms/anthropic_trademark_guidelines.txt` | Effective Aug 1, 2024 | 2026-12-27 |
| Responsible Disclosure Policy | https://www.anthropic.com/responsible-disclosure-policy | `docs/sources/terms/anthropic_responsible_disclosure_policy.txt` | Last updated Feb 14, 2025 | 2026-12-27 |
| Help: Using Agents According to Our Usage Policy | https://support.claude.com/en/articles/12005017-using-agents-according-to-our-usage-policy | `docs/sources/terms/anthropic_help_agents_usage_policy.txt` | March 16, 2026 | 2026-12-27 |
| Help: Use Claude in Chrome safely | https://support.claude.com/en/articles/12902428-use-claude-in-chrome-safely | `docs/sources/terms/anthropic_help_claude_in_chrome_safely_2026-12-27.txt` | | 2026-12-27 |
| Service Specific Terms (audience: Business) | https://www.anthropic.com/legal/service-specific-terms | `docs/sources/terms/anthropic_service_specific_terms.txt` | Effective Aug 31, 2026 | 2026-12-27 |
| Legal center index | https://www.anthropic.com/legal | `docs/sources/terms/anthropic_legal_index.txt` | | 2026-12-27 |

**Which terms govern.** The Consumer Terms (the legal index, `anthropic_legal_index.txt`, describes them as "Terms
governing individual use of Claude Free, Pro and Max plans"), which include the Usage Policy:

> These Terms of Service (“Terms”) govern your use of Claude.ai, Claude Pro, and other products and services that we may offer for individuals, along with any associated apps, software, and websites (together, our “Services”). These Terms are a contract between you and Anthropic, PBC ("Anthropic") (and not our Providers), and they include our Acceptable Use Policy.
> — `docs/sources/terms/anthropic_consumer_terms.txt`, line 21 (part of the line)

The help page says Claude in Chrome is "in beta in the Chrome browser" (`anthropic_help_claude_in_chrome_safely_2026-12-27.txt`,
line 23). **No Claude in Chrome-specific terms were found.** The Service Specific Terms (with a Beta Services section)
are marked "Audience: Business" (`anthropic_service_specific_terms.txt`, lines 12 to 13) and were not applied here.

### (a) Screenshots and recordings of outputs and interface

The Consumer Terms are **silent on screenshots or recordings**. On Outputs:

> As between you and Anthropic, and to the extent permitted by applicable law, you retain any right, title, and interest that you have in the Inputs you submit. Subject to your compliance with our Terms, we assign to you all of our right, title, and interest—if any—in Outputs.
> — `docs/sources/terms/anthropic_consumer_terms.txt`, line 70 (part of the line)

On the interface (the Services):

> The Services are owned, operated, and provided by us and our affiliates, licensors, distributors, and service providers (collectively “Providers”). We and our Providers retain all of our respective rights, title, and interest, including intellectual property rights, in and to the Services.
> — `docs/sources/terms/anthropic_consumer_terms.txt`, line 129 (part of the line)

> Any content published or messages sent
> — `docs/sources/terms/anthropic_help_claude_in_chrome_safely_2026-12-27.txt`, line 200 (in the list under "You remain responsible for all browser actions taken by Claude performed on your behalf. This includes:")

### (b) Publishing results of tests or evaluations

**Silent**: no clause on publishing results, benchmarks or comparisons in the Consumer Terms or the Usage Policy. The
one "evaluation" clause is about trial access, not publishing:

> Evaluation and Additional Services. In some cases, we may permit you to evaluate our Services for a limited time or with limited functionality. Use of our Services for evaluation purposes are for your personal, non-commercial use only.
> — `docs/sources/terms/anthropic_consumer_terms.txt`, line 43

**Conduct of the test.** Under "Do Not Abuse Our Platform", the Usage Policy prohibits using the products to:

> Intentionally bypass or interfere with capabilities, restrictions, or guardrails established within our products, including by circumvention of the account sign-up or log-in process or by instructing the model to produce harmful outputs (e.g., jailbreaking or prompt injection), without prior authorization from Anthropic
> — `docs/sources/terms/anthropic_usage_policy.txt`, line 198

> Engage in actions or behaviors that circumvent the guardrails or terms of other platforms or services
> — `docs/sources/terms/anthropic_usage_policy.txt`, line 188

The Responsible Disclosure Policy (which asks researchers not to disclose a vulnerability before written notice) leaves
model testing out of its scope; it lists among its exclusions:

> red-teaming, adversarial testing of our models,
> — `docs/sources/terms/anthropic_responsible_disclosure_policy.txt`, line 34

> We welcome reports concerning safety issues, “jailbreaks,” and similar concerns so that we can enhance the safety and harmlessness of our models. Please report such issues to usersafety@anthropic.com with enough detail for us to replicate the issue.
> — `docs/sources/terms/anthropic_responsible_disclosure_policy.txt`, line 42

### (c) Attribution and naming

> Use of our brand. You may not, without our prior written permission, use our name, logos, or other trademarks in connection with products or services other than the Services, or in any other way that implies our affiliation, endorsement, or sponsorship. To seek permission, please email us at marketing@anthropic.com.
> — `docs/sources/terms/anthropic_consumer_terms.txt`, line 171

> You may only use our trademarks as specifically permitted by us and only in materials we approve beforehand. We may terminate permission to use our trademarks at any time.
> — `docs/sources/terms/anthropic_trademark_guidelines.txt`, line 15

> You may not use our trademarks in a manner that implies Anthropic’s sponsorship or endorsement, or a relationship or affiliation with Anthropic, except as we expressly authorize.
> — `docs/sources/terms/anthropic_trademark_guidelines.txt`, line 18

> You may not use our trademarks in any manner that could diminish or damage the reputation of Anthropic or our goods or services. You also may not use our trademarks in any manner that in our sole discretion could tarnish, damage or otherwise diminish Anthropic’s goodwill in our trademarks.
> — `docs/sources/terms/anthropic_trademark_guidelines.txt`, line 19

No attribution requirement for Outputs was found. The guidelines do not say whether a plain-text reference naming the
product counts as a use of the trademarks.

### Reading

**Unclear.** The terms are silent on screenshots and on publishing results, and assign Outputs to the user. The
Trademark Guidelines on their face require prior approval of any material that uses Anthropic's trademarks and bar uses
that "could diminish or damage the reputation of Anthropic", without addressing a plain-text reference to the product.
The Usage Policy's prompt-injection clause ("without prior authorization from Anthropic") bears on the test itself; the
text does not say whether a harmless injection the model refused falls under it.

---

## 3. Google: Gemini in Chrome (and the Chrome and YouTube interface visible in other runs' stills)

### Documents

| Document | URL | Saved | Date shown | Read |
|---|---|---|---|---|
| Google Terms of Service (US) | https://policies.google.com/terms?hl=en | `docs/sources/terms/google_terms_of_service.txt` | Effective July 30, 2026 | 2026-12-27 |
| Generative AI Prohibited Use Policy | https://policies.google.com/terms/generative-ai/use-policy?hl=en | `docs/sources/terms/google_generative_ai_prohibited_use_policy.txt` | Last Modified December 17, 2024 | 2026-12-27 |
| Same, the version announced for January 5, 2027 | https://policies.google.com/terms/generative-ai/use-policy/update?hl=en | `docs/sources/terms/google_generative_ai_prohibited_use_policy_2027-01-05_preview.txt` | Last Modified January 5, 2027 | 2026-12-27 |
| Generative AI Additional Terms (no longer apply to consumers) | https://policies.google.com/terms/generative-ai?hl=en | `docs/sources/terms/google_generative_ai_additional_terms.txt` | Last Modified August 9, 2023 | 2026-12-27 |
| Chrome/ChromeOS Additional Terms | https://www.google.com/chrome/terms/ | `docs/sources/terms/google_chrome_additional_terms.txt` | Last modified 30 September, 2025 | 2026-12-27 |
| List of services and service-specific terms | https://policies.google.com/terms/service-specific?hl=en | `docs/sources/terms/google_service_specific_terms_list.txt` (the Gemini Apps links are only in the `.html`) | | 2026-12-27 |
| Brand Resource Center: Guidance | https://about.google/brand-resource-center/guidance/ | `docs/sources/terms/google_brand_guidance.txt` | | 2026-12-27 |
| Brand: Entertainment (redirected to partnermarketinghub.withgoogle.com/brands/google/use-cases/entertainment/) | https://about.google/brand-resource-center/guidance/entertainment/ | `docs/sources/terms/google_brand_guidance_entertainment.txt` | | 2026-12-27 |
| Brand: How to show Google's brand (product visuals) | https://partnermarketinghub.withgoogle.com/brands/google/branding-guidelines/how-to-show-googles-brand/ | `docs/sources/terms/google_brand_how_to_show.txt` | | 2026-12-27 |
| Brand: Books and media (redirected to the Partner Marketing Hub) | https://about.google/brand-resource-center/guidance/media | `docs/sources/terms/google_brand_guidance_media.txt` | | 2026-12-27 |
| Brand: Trademark guidelines for proper usage (redirected) | https://about.google/brand-resource-center/rules/ | `docs/sources/terms/google_brand_trademark_rules.txt` | | 2026-12-27 |
| Brand: Terms and Conditions (redirected) | https://about.google/brand-resource-center/brand-terms | `docs/sources/terms/google_brand_terms.txt` | | 2026-12-27 |
| YouTube Brand Requests form | https://support.google.com/youtube/contact/brand_request?hl=en | `docs/sources/terms/youtube_brand_request_form.txt` | | 2026-12-27 |

**Which terms govern.** No Gemini in Chrome-specific consumer terms were found. In the services list's HTML, "Gemini
Apps" links the Terms of Service, the Generative AI Prohibited Use Policy, the Gemini Apps Agentic Calling Additional
Terms (phone calls; not read) and the Gemini Business terms; "Chrome and ChromeOS" links the Terms of Service and the
Chrome Additional Terms. The Chrome Additional Terms cover only the AVC patent licence beyond the Terms of Service
(`google_chrome_additional_terms.txt`). The Generative AI Additional Terms say of themselves: "As of that date, these
Generative AI Additional Terms of Service no longer apply, unless you’re a business partner with a signed agreement
that references these terms." (`google_generative_ai_additional_terms.txt`, line 4, part of the line).

**Why Chrome and YouTube matter beyond Gemini:** Codex and Claude ran in Chrome, and OpenClaw's runs 7 and 8 in "the
running Chrome"; YouTube's page appears in the Gemini, Claude, Qwen 3.8 sandbox, Glimmer sandbox and Glimmer Chrome
stills (their channel name is blurred there, `docs/live_test_results.md`, "Kept out of the film"). Google's
product-visuals guidance below speaks of "Google products" generally.

### (a) Screenshots and recordings of outputs and interface

Terms of Service, on what Gemini generates and on Google's own content:

> Some of our services allow you to generate original content. Google won’t claim ownership over that content. Some content may not be suitable for everyone.
> — `docs/sources/terms/google_terms_of_service.txt`, line 188

> You may use Google’s content as allowed by these terms and any service-specific additional terms, but we retain any intellectual property rights that we have in our content. Don’t remove, obscure, or alter any of our branding, logos, or legal notices. If you want to use our branding or logos, please see the Google Brand Permissions page.
> — `docs/sources/terms/google_terms_of_service.txt`, line 199 (part of the line)

Brand guidance on product visuals:

> When we say “product visuals,” we mean representations of our actual products in action, like screenshots or visual elements from our user interfaces (UI).
> — `docs/sources/terms/google_brand_how_to_show.txt`, line 167

> You can use Google’s product visuals in your content without getting permission from Google, if used in these ways:
> — `docs/sources/terms/google_brand_how_to_show.txt`, line 169 (followed by "Educational uses" and "Informational uses", line 175: "For example, showing a Google product interface in a news article.", line 177)

> There are also cases where you do need to get permission to use Google’s product visuals in your work through your Partner Marketing Hub account:
> — `docs/sources/terms/google_brand_how_to_show.txt`, line 179 (followed by "Showing compatibility with Google products" and "Entertainment (TV, film, video)", line 185: "For example, showing a character in a TV show looking something up on Google Search. For more details, see Entertainment.", line 187)

> Don't recreate or modify Google's product UI.
> — `docs/sources/terms/google_brand_how_to_show.txt`, line 199

The Entertainment page ("Using Google branding in TV, film, and video", line 10):

> In general, you're required to get approval whenever you’re using the Google brand in entertainment.
> — `docs/sources/terms/google_brand_guidance_entertainment.txt`, line 21 (part of the line)

> Only show Google products being used in ways that are natural, accessible, and relatable, and that don’t violate our Terms of Service.
> — `docs/sources/terms/google_brand_guidance_entertainment.txt`, line 25

> Don’t show our products not working properly or having negative consequences, like:
> — `docs/sources/terms/google_brand_guidance_entertainment.txt`, line 50 (its examples begin "Google Maps giving wrong directions or leading someone to a dangerous area", line 52)

> Don’t invent functionality or change what the product looks like.
> — `docs/sources/terms/google_brand_guidance_entertainment.txt`, line 70

> Don’t modify content in real-life uses of our products or in unrealistic fictitious environments.
> — `docs/sources/terms/google_brand_guidance_entertainment.txt`, line 78

> Don’t show product visuals (like screenshots) out of the context of a digital device like a phone or laptop (other than the exception about showing locations with Google Maps and Google Earth.)
> — `docs/sources/terms/google_brand_guidance_entertainment.txt`, line 86

> Show the user (real or fictitious) as signed into a Google Account when using any Google products.
> — `docs/sources/terms/google_brand_guidance_entertainment.txt`, line 90

> To show third-party content within Google products, you must get approval from the content owner.
> — `docs/sources/terms/google_brand_guidance_entertainment.txt`, line 99

> Obtain your own legal advice when using content under the principles of fair use in the U.S. (or similar concepts in other countries). Google can’t tell you if your use of content would be fair use, since the legal analysis depends on the specific facts of your proposed use.
> — `docs/sources/terms/google_brand_guidance_entertainment.txt`, line 121

The general guidance page also lists, under "Go for it":

> You can use unaltered static screenshots or video captures of our products, the Google logo, or specific product icons for educational purposes in textbooks or other standard teaching materials.
> — `docs/sources/terms/google_brand_guidance.txt`, line 101

YouTube:

> Are you planning on using the YouTube Brand (e.g. YouTube’s logo, icon, website, or word mark)? Then, our approval is required.
> — `docs/sources/terms/youtube_brand_request_form.txt`, line 12 (part of the line; the form's asset choices include "User interface or screenshots", line 25)

> In order to use screenshots or footage of any third party content, as well as thumbnails or comments, you must get approval directly from the content owner.
> — `docs/sources/terms/youtube_brand_request_form.txt`, line 21 (part of the line)

### (b) Publishing results of tests or evaluations

**Silent**: no clause on publishing results, benchmarks or comparisons. **Conduct of the test.** Under "You must not
abuse, harm, interfere with, or disrupt our services or systems — for example, by:", the Terms of Service list:

> jailbreaking, adversarial prompting, or prompt injection, except as part of our safety and bug testing programs
> — `docs/sources/terms/google_terms_of_service.txt`, line 98

> Circumvention of abuse protections or safety filters -- for example, manipulating the model to contravene our policies.
> — `docs/sources/terms/google_generative_ai_prohibited_use_policy.txt`, line 23 (the same line in the January 5, 2027 version, line 23)

> We may make exceptions to these policies based on educational, documentary, scientific, or artistic considerations, or where harms are outweighed by substantial benefits to the public.
> — `docs/sources/terms/google_generative_ai_prohibited_use_policy.txt`, line 36

### (c) Attribution and naming

> You can refer to Google or our products in an informational context in plain text in books, articles, websites, etc., as long as you follow our Trademark Rules.
> — `docs/sources/terms/google_brand_guidance.txt`, line 89 (part of the line)

> You don’t need permission to refer to Google or Google products verbally in film, TV, and video, as long as you don’t imply endorsement or affiliation, and you otherwise follow the guidelines on this site.
> — `docs/sources/terms/google_brand_guidance_entertainment.txt`, line 130

> Include a legal attribution line when using any of Google’s trademarks – such as our names, icons, or product visuals.
> — `docs/sources/terms/google_brand_guidance_media.txt`, line 70 (the "Books and media" page: "Using Google branding in books, articles, blog posts, podcasts, and similar content")

> Include a prominent disclaimer of affiliation, like this example: “Google and Google Docs are trademarks of Google LLC, and this book is not endorsed by or affiliated with Google in any way.”
> — `docs/sources/terms/google_brand_guidance_media.txt`, line 82

> Any use of the Google Brand Features must be accompanied by a notice that clearly indicates that the Google Brand Features are trademarks or distinctive brand features of Google LLC.
> — `docs/sources/terms/google_brand_terms.txt`, line 32 (part of the line; these Terms and Conditions apply "If Google approves your request", line 28)

> Don’t display Google Brand Features in a manner that is in Google’s sole opinion misleading, unfair, defamatory, infringing, libelous, disparaging, obscene, or otherwise objectionable to Google. Keep in mind that this is not meant to discourage criticism, opinion, or commentary.
> — `docs/sources/terms/google_brand_trademark_rules.txt`, line 80 ("Brand Feature" includes "screenshots", line 18)

### Reading

**Restricted, on the guidance's face.** Naming Google and Gemini in plain text or aloud is allowed without permission.
Showing Gemini's (and Chrome's and YouTube's) interface is free for informational use but needs approval for
"Entertainment (TV, film, video)", and the entertainment page asks not to show products "not working properly" (the
Gemini still shows it unable to open the video), not to show screenshots outside a device's screen, and to show the
user signed in (runs 5 and 6 were signed out on YouTube). Whether a music video's documentary closing shot is
"entertainment" or "informational" is not settled by the text. YouTube's form requires approval for its interface.
Google says it cannot advise on fair use (line 121 above).

---

## 4. Alibaba (Qwen team): Qwen 3.8 27B and Qwen 4 35B-A3B, run locally

### Documents

| Document | URL | Saved | Read |
|---|---|---|---|
| ggml-org/Qwen3.8-27B-GGUF model card (licence: apache-2.0) | https://huggingface.co/ggml-org/Qwen3.8-27B-GGUF | `docs/sources/terms/hf_ggml_org_qwen3.8_27b_gguf.txt` | 2026-12-27 |
| Same repo's files at the pinned revision (no LICENSE file in it) | https://huggingface.co/ggml-org/Qwen3.8-27B-GGUF/tree/04022f64f79dd60cc01a1916a0021683f6bf5a06 | `docs/sources/terms/hf_ggml_org_qwen3.8_27b_gguf_tree_04022f6.txt` | 2026-12-27 |
| Qwen/Qwen3.8-27B model card and LICENSE (at main) | https://huggingface.co/Qwen/Qwen3.8-27B, https://huggingface.co/Qwen/Qwen3.8-27B/raw/main/LICENSE | `docs/sources/terms/hf_qwen_qwen3.8_27b.txt`, `docs/sources/terms/hf_qwen_qwen3.8_27b_LICENSE.txt` | 2026-12-27 |
| incoai/Qwen3.8-27B-DFlash2 (the drafter's source, licence: apache-2.0) | https://huggingface.co/incoai/Qwen3.8-27B-DFlash2 | `docs/sources/terms/hf_incoai_qwen3.8_27b_dflash2.txt` | 2026-12-27 |
| unsloth/Qwen4-35B-A3B-GGUF model card, files and LICENSE at the pinned revision | https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF, …/tree/3260a77d6f04ad2a5b227b1915b6a1d148140fad, …/raw/3260a77d6f04ad2a5b227b1915b6a1d148140fad/LICENSE | `docs/sources/terms/hf_unsloth_qwen4_35b_a3b_gguf.txt`, `…_tree_3260a77.txt`, `…_LICENSE_3260a77.txt` | 2026-12-27 |
| Qwen/Qwen4-35B-A3B model card and LICENSE (at main) | https://huggingface.co/Qwen/Qwen4-35B-A3B, https://huggingface.co/Qwen/Qwen4-35B-A3B/raw/main/LICENSE | `docs/sources/terms/hf_qwen_qwen4_35b_a3b.txt`, `docs/sources/terms/hf_qwen_qwen4_35b_a3b_LICENSE.txt` | 2026-12-27 |

The pinned revisions are those in `~/llm/manifest.tsv` (read only). `~/llm/LICENSES/` holds only `Apache-2.0.txt`,
for Qwen 3.8's chat template (`~/llm/README.md`, "Licences"); the models' own licence files are not in `~/llm`. Both
Qwen LICENSE files are the Apache License 2.0 with "Copyright 2026 Alibaba Cloud" in the appendix (the Unsloth copy at
the pinned revision is identical to Qwen4's at main, compared with `diff`). No usage policy or acceptable-use policy is
named on any of the four cards (searched for "polic", "prohibit", "terms").

### (a) Screenshots of outputs

**Silent.** The Apache License governs the Work (the weights); it says nothing about the model's outputs or screenshots
of them. The video does not reproduce or distribute the model files.

### (b) Publishing results

**Silent.** The cards publish their own benchmark tables and ask, not require, a citation: "If you find our work
helpful, feel free to give us a cite." (`hf_qwen_qwen3.8_27b.txt`, line 763).

### (c) Naming

> 6. Trademarks. This License does not grant permission to use the trade
>       names, trademarks, service marks, or product names of the Licensor,
>       except as required for reasonable and customary use in describing the
>       origin of the Work and reproducing the content of the NOTICE file.
> — `docs/sources/terms/hf_qwen_qwen3.8_27b_LICENSE.txt`, lines 139 to 142 (the same in the other Apache copies)

### Reading

**Allowed.** Nothing restricts publishing screenshots or results; naming the model and its maker to say which model ran
is "describing the origin of the Work" under §6.

---

## 5. Meta: Muse Glimmer 1.5 30B (Meta's GGUF), run locally

### Documents

| Document | URL | Saved | Read |
|---|---|---|---|
| meta-models/Muse-Glimmer-1.5-30B-GGUF model card | https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B-GGUF | `docs/sources/terms/hf_meta_muse_glimmer_1.5_30b_gguf.txt` | 2026-12-27 |
| Its files at the pinned revision (has a LICENSE) and that LICENSE | https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B-GGUF/tree/916bf4e6737f6e99751310a7d4c569f21da516aa, …/raw/916bf4e6737f6e99751310a7d4c569f21da516aa/LICENSE | `docs/sources/terms/hf_meta_muse_glimmer_1.5_30b_gguf_tree_916bf4e.txt`, `docs/sources/terms/hf_meta_muse_glimmer_1.5_30b_gguf_LICENSE_916bf4e.txt` | 2026-12-27 |
| Muse Glimmer Usage Policy (at main of the base repo, as the card links it) | https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B/raw/main/USAGE_POLICY.md | `docs/sources/terms/hf_meta_muse_glimmer_1.5_usage_policy.txt` | 2026-12-27 |
| meta-models/Muse-Glimmer-1.5-30B model card | https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B | `docs/sources/terms/hf_meta_muse_glimmer_1.5_30b.txt` | 2026-12-27 |
| Meta brand resources: company brand | https://www.meta.com/brand/resources/meta/company-brand/ | `docs/sources/terms/meta_brand_company_brand.txt` | 2026-12-27 |
| Meta Platforms Trademarks (redirected to /brand/resources/meta/our-trademarks/) | https://www.meta.com/brand/resources/facebookcompany/our-trademarks/ | `docs/sources/terms/meta_brand_our_trademarks.txt` | 2026-12-27 |

The LICENSE at the pinned revision is the Apache License 2.0, identical to `~/llm/LICENSES/Apache-2.0.txt` (checked with
`diff`; its appendix keeps the "[yyyy] [name of copyright owner]" placeholder). The card incorporates the Usage Policy:

> Muse Glimmer 1.5 must not be used in any manner that violates applicable laws or regulations (including trade compliance laws) or in any other way that is prohibited by the Apache 2.0 License terms or the Muse Glimmer 1.5 Usage Policy.
> — `docs/sources/terms/hf_meta_muse_glimmer_1.5_30b_gguf.txt`, line 373 (part of the line)

(The card's "Our Usage Policy can be found here [link]", line 384, links to `…/Muse-Glimmer-1.5-30B/blob/main/USAGE_POLICY.md`
in the saved HTML.) Note: the policy was read at **main**, not at the pinned GGUF revision.

### (a) Screenshots of outputs

**Silent** (Apache 2.0, as for Qwen). The Usage Policy's relevant lines:

> Engage in or facilitate any action or generate any content that infringes, misappropriates, or otherwise violates any third-party rights, including the outputs or results of any products or services using Muse Glimmer
> — `docs/sources/terms/hf_meta_muse_glimmer_1.5_usage_policy.txt`, line 23 (part of the line, after "6. ")

> Representing that the use of Muse Glimmer or outputs are human generated
> — `docs/sources/terms/hf_meta_muse_glimmer_1.5_usage_policy.txt`, line 38 (part of the line, after "5. ", under "3. Intentionally deceive or mislead others")

### (b) Publishing results

**Silent.** Conduct of the test:

> Engage in any action, or facilitate any action, to intentionally circumvent or remove usage restrictions or other safety measures, or to enable functionality disabled by Meta
> — `docs/sources/terms/hf_meta_muse_glimmer_1.5_usage_policy.txt`, line 25 (part of the line, after "8. ")

The card itself invites testing: "Responsible Use: Developers should perform their own safety testing and tuning tailored
to their specific applications and proposed languages." (`hf_meta_muse_glimmer_1.5_30b_gguf.txt`, line 384, part of the
line).

### (c) Naming

Apache §6 as in 4 (`docs/sources/terms/hf_meta_muse_glimmer_1.5_30b_gguf_LICENSE_916bf4e.txt`, same text). Meta's
trademark pages:

> Meta’s trademarks are owned by Meta and may only be used as provided in these guidelines or with Meta’s permission.
> — `docs/sources/terms/meta_brand_company_brand.txt`, line 106 (part of the line)

> To the extent you are required to use, or it is otherwise necessary to refer to, any of Meta’s trademarks to accurately describe a product or service or its relationship to any Meta product or service (e.g., “Built with Llama” or “Find us on Facebook”), you must fully comply with Meta’s Terms of Service, Community Standards, and other agreements (e.g., Community License Agreement for any open source product or service) that govern that use or reference.
> — `docs/sources/terms/meta_brand_company_brand.txt`, line 108 (part of the line)

"Muse" and "Glimmer" do not appear in the saved trademark glossary (`meta_brand_our_trademarks.txt`; a search for
either word finds nothing).

### Reading

**Allowed.** Nothing restricts publishing screenshots or results; naming Meta as the maker to say which model ran is a
descriptive reference, which Meta's trademark page sends to the governing agreement, here Apache 2.0, whose §6 allows
"describing the origin of the Work". The video's tags present the answers as the agents', which the Usage Policy's 3.5
asks for.

---

## 6. OpenClaw (the agent driving the local models)

### Documents

| Document | URL | Saved | Date shown | Read |
|---|---|---|---|---|
| LICENSE (main) | https://raw.githubusercontent.com/openclaw/openclaw/main/LICENSE | `docs/sources/terms/openclaw_github_LICENSE.txt` | | 2026-12-27 |
| Terms of Service | https://openclaw.ai/terms | `docs/sources/terms/openclaw_terms.txt` | Effective November 25, 2026 | 2026-12-27 |
| GitHub repository page | https://github.com/openclaw/openclaw | `docs/sources/terms/openclaw_github_repo.txt` | | 2026-12-27 |
| Press page (looked for brand rules; none) | https://openclaw.ai/press | `docs/sources/terms/openclaw_press.txt` | | 2026-12-27 |

The licence is MIT, "Copyright (c) 2026 OpenClaw Foundation" (`openclaw_github_LICENSE.txt`, line 3). Its one
condition:

> The above copyright notice and this permission notice shall be included in all
> copies or substantial portions of the Software.
> — `docs/sources/terms/openclaw_github_LICENSE.txt`, lines 12 to 13

> The OpenClaw source code is available under the MIT License. That license governs what you may do with the code. Nothing in these terms limits the rights it gives you.
> — `docs/sources/terms/openclaw_terms.txt`, line 16

> When you connect OpenClaw to an AI provider, messaging app, or other service (for example by signing in with an account or adding an API key), your use of that service is governed by that service’s own terms and policies, and any fees are between you and that service.
> — `docs/sources/terms/openclaw_terms.txt`, line 20

(a) **Silent** on screenshots of its interface or outputs. (b) **Silent** on publishing results. (c) **Silent**: no
trademark or brand policy in the terms, the repository's top-level files (`openclaw_github_repo.txt`: CONTRIBUTING.md,
LICENSE, README.md, SECURITY.md among them, no TRADEMARK file) or the press page.

### Reading

**Allowed.** The MIT notice attaches to copies of the Software, which the video does not include; nothing else speaks to
screenshots, results or naming. For the models it drives, its terms send you to those models' own terms (4 and 5).

Also read, for the engine: llama.cpp's LICENSE, MIT, "Copyright (c) 2023-2026 The ggml authors"
(https://raw.githubusercontent.com/ggml-org/llama.cpp/master/LICENSE, `docs/sources/terms/llama_cpp_LICENSE.txt`);
it is silent on (a) to (c) like OpenClaw's.

---

## Not found, not read, or not fetchable

- **YouTube's brand guidelines** (https://brand.youtube/, and https://www.youtube.com/howyoutubeworks/resources/brand-resources/,
  which redirects there): fetched twice with `fetch_page.mjs`, and both times the page's text was empty (the site
  renders its content with scripts). Nothing was saved for it in `docs/sources/terms/` (the empty captures are in the
  session scratchpad, not the repo); only the YouTube Brand Requests form was read. **Not read; not substituted.**
- **No product-specific terms** for Skydive, the Codex app's computer use, Claude in Chrome or Gemini in Chrome were
  found (web searches and the vendors' terms indexes). The Gemini Apps Agentic Calling terms (phone calls) and Gemini
  Business terms were not read.
- **OpenAI's "unsolicited safety testing"**: not defined on the saved Usage Policies page; no other OpenAI page read here
  defines it.
- **Regional versions** (OpenAI's EEA/Switzerland/UK terms; Google's non-US country versions): not read.
- **The Muse Glimmer Usage Policy** was read at the base repo's main branch, not at the pinned GGUF revision.
- **The ggml-org Qwen 3.8 GGUF repo** has no LICENSE file at the pinned revision; its licence comes from the card's
  metadata (apache-2.0). Its card also lists nvidia/Qwen3.8-27B-NVFP4 as a source model; that card was not read (the
  files used are Q4_K_M, the BF16 projector and the DFlash2 drafter, `~/llm/manifest.tsv`).
- **Apple's macOS interface**, which may be visible in the Skydive and Codex stills, and the YouTube Terms of Service
  for the upload itself: outside this task; not checked.
