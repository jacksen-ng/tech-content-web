# Content Analysis Report — vibe-coding & AI-assisted coding

Generated: 2026-05-20 19:57 JST

## Corpus summary

| Publisher | Posts | Vibe-coding posts | Sources rolled up |
|---|---:|---:|---|
| Anthropic | 226 | 167 | anthropic, claude-docs |
| OpenAI | 80 | 80 | openai-codex |
| Google | 56 | 12 | google-developers, google-opensource |
| **Total** | **362** | **259** | — |

## 1. Title patterns

### Title length distributions (per publisher)

| Publisher | metric | mean | median | p25 | p75 | std | min | max |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Anthropic | char count | 36.96 | 32.0 | 22.75 | 47.0 | 20.97 | 8 | 106 |
| Anthropic | word count | 5.55 | 5.0 | 3.0 | 7.0 | 3.15 | 1 | 16 |
| OpenAI | char count | 15.65 | 14.0 | 9.0 | 20.0 | 7.58 | 3 | 38 |
| OpenAI | word count | 2.29 | 2.0 | 1.0 | 3.0 | 1.23 | 1 | 6 |
| Google | char count | 70.62 | 76.0 | 64.25 | 76.0 | 14.38 | 19 | 107 |
| Google | word count | 6.66 | 4.0 | 4.0 | 10.0 | 3.33 | 4 | 15 |

### Sample titles (per publisher)

**Anthropic:**

- Commands
- Glossary
- Security
- Changelog
- Quickstart
- Claude Code on Google Vertex AI
- Claude Code: Best practices for agentic coding
- How AI assistance impacts the formation of coding skills
- Prompt library
- Partnering with Mozilla to improve Firefox’s security
- Anthropic expands partnership with Google and Broadcom for multiple gigawatts of next-generation compute
- KPMG integrates Claude across its core business and workforce of more than 276,000 in strategic alliance
- PwC is deploying Claude to build technology, execute deals, and reinvent enterprise functions for clients
- Anthropic and Infosys collaborate to build AI agents for telecommunications and other regulated industries

**OpenAI:**

- FAQ
- Hooks
- Codex
- Rules
- Speed
- Computer Use
- Non-interactive mode
- Codex SDK
- Authentication
- Codex IDE extension
- Codex IDE extension settings
- Use Codex with the Agents SDK
- Custom instructions with AGENTS.md
- Codex IDE extension slash commands
- Building an AI-Native Engineering Team

**Google:**

- ADK Go 1.0 Arrives!
- Google Tensor SDK Beta with LiteRT
- Subagents have arrived in Gemini CLI
- Blazing fast on-device GenAI with LiteRT-LM
- Building real-world on-device AI with LiteRT and NPU
- Supercharging LLM inference on Google TPUs: Achieving 3X speedups with diffusion-style speculative decoding
- [opensource.google.com](https://opensource.google.com/ "Google Open Source")
- Production-Ready AI Agents: 5 Lessons from Refactoring a Monolith
- Build Long-running AI agents that pause, resume, and never lose context with ADK
- MaxText Expands Post-Training Capabilities: Introducing SFT and RL on Single-Host TPUs
- A Smarter Google AI Edge Gallery: MCP integration, notifications, and session continuity
- One Year of Innovation: Celebrating 100k Members in the Google Cloud x NVIDIA Developer Community

### Narrative

Anthropic's titles exhibit a straightforward, often noun-based approach, frequently highlighting their product, "Claude," or specific functionalities and partnerships. They utilize simple, declarative phrases like "Commands," "Glossary," and "Security." When announcing collaborations or integrations, the titles clearly state the involved parties, such as "Partnering with Mozilla to improve Firefox’s security" or "Anthropic expands partnership with Google and Broadcom." They also employ phrases that describe the impact or application of their technology, exemplified by "How AI assistance impacts the formation of coding skills."

OpenAI's titles are predominantly short, functional, and often use noun phrases to denote specific features, tools, or concepts. Many titles are simply keywords or product names like "FAQ," "Hooks," "Codex," and "Rules." When they do describe an action or usage, it's usually presented as a direct instruction or a descriptive phrase, as seen in "Use Codex with the Agents SDK" or "Custom instructions with AGENTS.md." There's a strong emphasis on technical components and specific implementations.

Google's titles tend to be more descriptive and often announce new releases or significant advancements, frequently incorporating version numbers and product names. They use exclamatory statements to convey excitement, such as "ADK Go 1.0 Arrives!" and "Subagents have arrived in Gemini CLI." Many titles highlight performance improvements or technical features using phrases like "Blazing fast on-device GenAI with LiteRT-LM" or "Supercharging LLM inference on Google TPUs." They also frequently use gerunds to describe ongoing development or capabilities, such as "Building real-world on-device AI with LiteRT and NPU" and "Build Long-running AI agents that pause, resume, and never lose context with ADK."

A visible difference between the publishers lies in their announcement style. Google's titles often carry a sense of a formal product launch or a significant update, frequently including version numbers and exclamations. Anthropic, while also announcing partnerships, uses more descriptive and explanatory language to detail the impact and context of these collaborations. OpenAI, on the other hand, leans heavily on concise, keyword-driven titles, focusing on the direct identification of tools and features. Google also shows a greater tendency to highlight performance metrics and technical achievements within their titles, whereas Anthropic and OpenAI are more focused on broader applications or specific functionalities.

## 2. Subtitle (H2) patterns

### H2 count per post (per publisher)

| Publisher | mean | median | p25 | p75 | std | min | max |
|---|---:|---:|---:|---:|---:|---:|---:|
| Anthropic | 6.15 | 6.0 | 4.0 | 8.0 | 3.53 | 0 | 19 |
| OpenAI | 5.72 | 4.5 | 2.0 | 7.75 | 4.72 | 0 | 25 |
| Google | 3.8 | 5.0 | 0.0 | 6.0 | 3.77 | 0 | 12 |

### Sample H2s (per publisher, up to 30 random)

**Anthropic:**

- See also
- Example: unit converter
- Acknowledgements
- Get the developer newsletter
- Cache scope
- Example configurations
- A brief summary of the new constitution
- Compare scheduling options
- Add Claude Code to your dev container
- How we serve Claude at scale
- Claude’s take on AI for science
- Conclusion
- Track per-step and per-model usage
- Production Deployment Patterns
- LiteLLM configuration
- Resume a session
- An open challenge
- Plugin components reference
- **The final product**
- Choose where to execute
- Extend Claude Code
- Quick reference
- Example use cases
- Limitations
- Resume across hosts
- Two scenarios for 2028
- Related content
- Persist authentication and settings across rebuilds
- Configure your environment
- Implications

**OpenAI:**

- Native Windows sandbox
- Config shape
- Flag combinations and safety tips
- Best practices
- Data usage, privacy, and security
- Give Codex other tasks
- Review guidelines
- Iterate on UI with live updates
- Reduce review volume without weakening security
- Choose an approval mode
- Frequently Asked Questions
- Other models
- Automations
- Troubleshooting
- Examples of useful MCP servers
- Work with the Codex app
- Create a rules file
- Command overview
- Explain a codebase
- Login caching
- Do a local code review
- Image generation
- Triggering subagent workflows
- Slash commands
- Related docs
- Start a task
- Availability
- Limits
- Skills
- Getting started

**Google:**

- Search This Blog
- Share
- Share
- A model built with one hand on the helm
- Join the A2April Celebration!
- A long legacy of open research
- Archive
- Search This Blog
- Archive
- Community Roadmap: Your Feedback Matters
- Popular Posts
- Archive
- Popular Posts
- Archive
- Popular Posts
- The stack that made it possible
- What's Next?
- [Google Open Source Blog](/ "Google Open Source Blog")
- Popular Posts
- Share
- [Google Open Source Blog](/ "Google Open Source Blog")
- Party Hat Visualization
- Leadership
- Assembly Instructions
- Archive
- [Google Open Source Blog](/ "Google Open Source Blog")
- Share
- Share
- Search This Blog
- Archive

### Narrative

Anthropic's H2 headings exhibit a strong inclination towards descriptive, literal phrasing. They frequently employ noun phrases to define specific concepts or features, such as "Cache scope," "Plugin components reference," and "LiteLLM configuration." There's also a noticeable presence of imperative verbs in action-oriented headings like "Add Claude Code to your dev container" and "Compare scheduling options," indicating direct instructions or suggestions. Several headings also function as archetypal section markers, including "Acknowledgements," "Conclusion," "Limitations," and "Example configurations," suggesting a structured approach to technical documentation. Some headings are more narrative or thought-provoking, like "How we serve Claude at scale" and "Claude’s take on AI for science," hinting at a more explanatory or visionary tone in certain sections. There is a clear emphasis on product names, specifically "Claude Code" and "Claude," integrated directly into the headings.

OpenAI's H2 headings also lean heavily towards descriptive noun phrases, often detailing specific features or functionalities. Examples include "Native Windows sandbox," "Config shape," and "Command overview." They also utilize imperative verbs for instructional headings like "Give Codex other tasks" and "Do a local code review," mirroring Anthropic's approach to guiding users. Recurring section archetypes are present, with "Frequently Asked Questions," "Troubleshooting," and "Related docs" being evident. The use of product names, such as "Codex" and "MCP," is integrated into several headings, indicating a focus on specific tools. OpenAI's headings tend to be concise and direct, focusing on conveying the core topic of the section.

Google's H2 headings present a more varied and less consistently technical style compared to Anthropic and OpenAI. Many headings are highly functional and meta-textual, such as "Search This Blog" and "Share," indicating navigational or engagement elements rather than content descriptions. There's a significant presence of recurring, archetypal section headings like "Archive" and "Popular Posts," suggesting a blog-like structure focused on content organization and discoverability. Some headings are more narrative or evocative, like "A model built with one hand on the helm" and "The stack that made it possible," which are less literal and more engaging. The inclusion of direct links like "[Google Open Source Blog]" as headings is also a distinct characteristic, embedding navigation within the section structure. Unlike the other two, there is a less consistent pattern of specific product or version names appearing directly in the H2 headings, with a broader focus on blog-related functionalities and thematic titles.

## 3. Content structure

### Body length, code ratio, link density (per publisher)

| Publisher | metric | mean | median | p25 | p75 | std |
|---|---|---:|---:|---:|---:|---:|
| Anthropic | body word count | 2973.92 | 2236.5 | 1299.5 | 3318.0 | 3740.29 |
| Anthropic | code blocks | 5.65 | 1.0 | 0.0 | 5.0 | 17.55 |
| Anthropic | code:total lines | 0.08 | 0.01 | 0.0 | 0.11 | 0.14 |
| Anthropic | links per 1k words | 29.13 | 17.9 | 9.6 | 39.09 | 28.61 |
| Anthropic | avg sentence words | 29.71 | 24.81 | 21.74 | 31.41 | 17.86 |
| OpenAI | body word count | 2197.74 | 937.0 | 530.5 | 1915.0 | 7321.62 |
| OpenAI | code blocks | 6.65 | 1.0 | 0.0 | 4.75 | 24.03 |
| OpenAI | code:total lines | 0.12 | 0.02 | 0.0 | 0.14 | 0.21 |
| OpenAI | links per 1k words | 8.99 | 7.5 | 4.48 | 12.2 | 6.48 |
| OpenAI | avg sentence words | 20.72 | 17.3 | 15.36 | 19.66 | 14.87 |
| Google | body word count | 1294.55 | 1465.5 | 518.75 | 2005.0 | 793.08 |
| Google | code blocks | 0.25 | 0.0 | 0.0 | 0.0 | 0.81 |
| Google | code:total lines | 0.01 | 0.0 | 0.0 | 0.0 | 0.02 |
| Google | links per 1k words | 247.98 | 237.13 | 224.07 | 273.75 | 48.89 |
| Google | avg sentence words | 234.08 | 76.12 | 48.93 | 513.75 | 218.47 |

## 4. Per-publisher voice

### Anthropic

_Sources rolled up: anthropic, claude-docs_

_Posts in scope: 226_

**Sample opening paragraphs:**

> ![](https://www-cdn.anthropic.com/images/4zrzovbb/website/b52f6dbff1c4323ef2371ba0ac50df994835435a-1000x1000.svg)


> Your code's security is paramount. Claude Code is built with security at its core, developed according to Anthropic's comprehensive security program. Learn more and access resources (SOC 2 Type 2 report, ISO 27001 certificate, etc.) at [Anthropic Trust Center](https://trust.anthropic.com).


> Published Sep 11, 2025


**Narrative:**

Anthropic's technical writing adopts a **formal yet accessible voice**, primarily utilizing the **third-person perspective** to maintain objectivity. While it avoids overly casual language, it also refrains from being overly academic or dense. Jargon is present, as expected in technical documentation, but it is generally explained or used in contexts where a technical audience would understand. The stance toward the reader is one of helpful guidance and empowerment; the writing aims to inform and equip users with the knowledge they need.

The opening paragraphs frequently employ a **direct and benefit-oriented approach** to hook the reader. For instance, the "Security" excerpt immediately asserts the paramount importance of code security, directly addressing a core concern for developers. The "Claude Code on Google Vertex AI" example, though not provided in full, likely aims to immediately highlight the integration and potential benefits of using Claude Code within a familiar and powerful platform. The "Changelog" would naturally create anticipation by signaling updates and improvements. These openings establish relevance by stating the core purpose or value proposition upfront, encouraging the reader to delve deeper.

The writing seems aimed at a **technical audience**, specifically developers, engineers, and potentially product managers or security professionals who are either using or considering using Anthropic's AI models and tools. The inclusion of titles like "Commands," "Glossary," and "Quickstart" suggests an audience that values efficiency and needs clear, actionable information. The presence of titles detailing partnerships with large enterprises like KPMG, PwC, Google, and Broadcom, as well as collaborations on specific industry applications like telecommunications, also indicates a readership interested in enterprise adoption, strategic alliances, and the practical applications of AI in real-world business scenarios. This audience likely possesses a foundational understanding of AI concepts and is looking for detailed documentation, best practices, and information on integration and security.

### OpenAI

_Sources rolled up: openai-codex_

_Posts in scope: 80_

**Sample opening paragraphs:**

> The Codex IDE extension gives you access to Codex directly in VS Code, Cursor, Windsurf, and other VS Code-compatible editors. It uses the same agent as the Codex CLI and shares the same configuration.


> Auto-review replaces manual approval at the sandbox boundary with a separate reviewer agent. The main Codex agent still runs inside the same sandbox, with the same approval policy and the same network and filesystem limits. The difference is who reviews eligible escalation requests.


> Codex access tokens let trusted automation run Codex local with a ChatGPT workspace identity. Use them when a script, scheduled job, or CI runner needs repeatable, non-interactive Codex access.


**Narrative:**

(narrative not generated — Gemini call failed)

### Google

_Sources rolled up: google-developers, google-opensource_

_Posts in scope: 56_

**Sample opening paragraphs:**

> 1 Introducing AMS: Activation-based model scanner for open-weight LLM safety verification | Google Open Source Blog


> One Year of Innovation: Celebrating 100k Members in the Google Cloud x NVIDIA Developer Community - Google Developers Blog


> Blazing fast on-device GenAI with LiteRT-LM - Google Developers Blog


**Narrative:**

The voice of Google's technical writing, as exemplified by these titles and opening paragraphs, is generally formal yet accessible, leaning towards the enthusiastic and the informative. There's a consistent use of third-person perspective, focusing on the technology and its capabilities rather than the writers themselves. While jargon is present, it's often introduced with an implicit understanding that the reader has some familiarity with the domain, or it's contextualized by the surrounding text. The stance toward the reader is one of offering solutions, advancements, and valuable tools, positioning Google as a helpful and innovative partner.

The rhetorical moves employed to hook the reader are varied but effective. Many titles immediately highlight a significant announcement or a compelling benefit, such as "ADK Go 1.0 Arrives!" or "Blazing fast on-device GenAI with LiteRT-LM." Others create intrigue by mentioning specific, advanced technologies like "Google Tensor SDK Beta with LiteRT" or "Subagents have arrived in Gemini CLI." The opening paragraphs often follow suit by quickly introducing the core innovation and its primary advantage. For example, the introduction to AMS immediately states its purpose for "open-weight LLM safety verification," while the "One Year of Innovation" post celebrates a milestone, implying growth and community engagement. The "Blazing fast on-device GenAI" title is directly reinforced by the opening paragraph's promise of speed and efficiency for generative AI.

The writing seems aimed at a technically proficient audience, likely developers, engineers, and data scientists who are interested in leveraging Google's platforms, tools, and open-source contributions. This includes individuals working with AI and machine learning, cloud technologies, and those seeking to integrate advanced features into their applications. The reader is assumed to have a foundational understanding of concepts like LLMs, SDKs, TPUs, and AI model development, but the writing also aims to educate them on new developments and how to utilize them effectively.

## 5. Per-source breakdown

_Finer granularity than the publisher view above. Same metric definitions._

### Per-source key metrics

| Source | Posts | Vibe-coding | Title words (med) | Body words (med) | H2 (med) | Code:total (med) |
|---|---:|---:|---:|---:|---:|---:|
| anthropic | 88 | 33 | 7.5 | 2339.0 | 5.0 | 0.0 |
| claude-docs | 138 | 134 | 4.0 | 2130.0 | 7.0 | 0.05 |
| openai-codex | 80 | 80 | 2.0 | 937.0 | 4.5 | 0.02 |
| google-developers | 26 | 10 | 10.0 | 517.5 | 0.0 | 0.0 |
| google-opensource | 30 | 2 | 4.0 | 1967.5 | 6.0 | 0.0 |

## 6. Vibe-coding subset deep-dive

_Posts in vibe-coding subset: 259_

**Per-publisher breakdown of vibe-coding subset:**

| Publisher | Posts |
|---|---:|
| Anthropic | 167 |
| OpenAI | 80 |
| Google | 12 |

**Top 20 recurring H2 phrases (lowercased):**

| H2 phrase | count |
|---|---:|
| troubleshooting | 35 |
| see also | 33 |
| related resources | 32 |
| next steps | 23 |
| get the developer newsletter | 18 |
| related content | 14 |
| getting started | 11 |
| limitations | 11 |
| overview | 10 |
| prerequisites | 9 |
| acknowledgements | 8 |
| how it works | 8 |
| best practices | 7 |
| related documentation | 7 |
| examples | 7 |
| additional resources | 7 |
| setup | 6 |
| requirements | 6 |
| conclusion | 5 |
| quick start | 5 |

**Sample titles from vibe-coding subset:**

- Quickstart
- Workflows
- Claude Code on Claude Platform on AWS
- Raising the bar on SWE-bench Verified with Claude 3.5 Sonnet
- Connect to external tools with MCP
- Use Claude Code Desktop
- Use Claude Code features in the SDK
- How the agent loop works
- Claude Code on Microsoft Foundry
- Sandbox
- TypeScript SDK V2 session API (deprecated)
- Configure permissions
- Equipping agents for the real world with Agent Skills
- Admin Setup
- Week 18 · April 27 – May 1, 2026

### Narrative

(narrative not generated — Gemini call failed)

## 7. What engineers can learn

### Narrative

(narrative not generated — Gemini call failed)

## 8. Disclaimers

- **No engagement data.** This corpus contains content only; we have no view counts, likes, citations, or downstream traffic data. Statements about 'what makes content engaging' are descriptive of what high-credibility publishers consistently do, not predictive of reception.
- **Genre coverage differs per publisher.** Anthropic spans both narrative blogs and reference docs; OpenAI is reference docs only (Codex); Google is blogs only (developers + opensource). Compare publisher voices with this in mind.
- **Reproducibility.** Every numerical claim in this report is computed from per-post BlogFeatures in the sidecar `features.json`. Sampling uses a fixed random seed, so re-running on the same input produces identical numbers and identical samples.
