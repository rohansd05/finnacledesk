# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. Module 1: The project is divided into four main parts: the UI for taking user input, the server for handling HTTP requests, the handler for managing the main logic, and the gemini AI agent for communicating with the AI. Each part has its own responsibility, which makes the project easier to understand, test, and maintain. There is no need to use a database when a simple CSV file is enough for handling around 10 users. Similarly, using microservices or React would add unnecessary complexity for such a small project. It is better to start with a simple structure and add more technologies only when they are actually needed.
Module 3a: The chat page sends requests to FastAPI, which passes them to the handler and then to Gemini and the MCP server for tool usage. The MCP runtime gets the asker_id from the system, not from the AI model, for security. We avoided adding unnecessary features like a database, sessions, authentication, remote logging, caching, and extra validation everywhere. Each component has its own responsibility, making it easier to add new modules without changing the existing structure.

2. Module 2: Three layers ensure that citations are genuine. ChromaDB retrieves actual rules from the handbook, Python filters out any fake rule IDs, and tests verify that real citations are retained while fake ones are removed. For example, FIN-099 is filtered out, while FIN-001 stays. The answer may not always be correct, but the cited sources remain genuine, making the system easier to audit.

3. Module 3a: The tool does not accept an employee's name or ID as input because it has no input fields, and Pydantic rejects any extra input. The asker_id is provided only through system metadata. The tool filters data based on this ID, so employees cannot access others' information. It also raises an error if asker_id is missing. Other safety features, such as refusal checks, call limits, and approval, will be added in Module 3b.

4. Module 1: If Gemini fails due to network issues, rate limits, or an overloaded server, the Tenacity library automatically retries the request up to 3 times. It waits for 1 second before the first retry and 2 seconds before the next one. If the request still fails, it raises a GeminiAPIError, and the handler displays a message to the user saying, "I'm having trouble connecting right now." The check.py file is used to test whether everything is working properly, including the API key and the connection to the Gemini endpoint, before the application is used.

5. Module 1: The Gemini model only receives the user's message and the system instruction ("You are FinnacleDesk..."). The API key is safely stored in the .env file and is never shared with the model. Similarly, the employee's ID and name are handled by the backend and are not sent to Gemini. For learning and testing purposes, only sample questions are used. This helps maintain employee privacy because Gemini can answer the questions without needing to know the identity or personal details of the person asking them.
Module 3a: The model receives only the user's message, relevant handbook passages, and tool descriptions to help generate accurate answers. It never receives the asker's ID, API keys, employee names, or other employees' claims. The asker_id stays in system metadata, API keys are accessed only by call_gemini(), and tool filtering ensures that only the asker's data is returned. In short, the model gets the question, context, and tool details, while identity and sensitive information remain in the system layer.

6. Module 2: The system uses three main techniques: vector embeddings to convert text into numbers that capture meaning, cosine similarity to find the most relevant handbook rules, and set intersection in Python to remove fake rule IDs. Embeddings help find information based on meaning rather than exact words, cosine similarity helps identify the closest matches, and set intersection ensures that only genuine rule IDs are shown to users.

7. Module 1: Each response displays the number of tokens used and the time taken just below the answer (for example, "82 tokens in 0.59 seconds"). LangSmith uses this token information to estimate the API cost. A typical response uses around 40 input tokens and 40 output tokens, which costs only a fraction of a cent.
Module 2: Each answer uses around 400–800 tokens, costs approximately $0.0002–$0.0004, and takes about 2–2.2 seconds. Out of this, search takes 1.1 seconds for embedding and ChromaDB retrieval, while Gemini takes around 0.9 seconds to generate the response. Module 3b may require 2–3 AI calls for embedding the question, generating the reply, and optionally reranking or validating it. The evaluation report has not been added yet but will include token costs, response time targets, and cost per question.
Module 3a: Each reply uses around 700 tokens, costs approximately $0.00006 using Gemini Flash Lite, and takes about 1.5–2 seconds. Module 3b may need 2–3 AI calls: the first to decide which tool to use, the second to generate a reply using the tool results, and an optional third if the wrong tool is selected. An evaluation report has not been created yet, but it would track answer accuracy, p50/p99 response time, cost per reply, and token savings through caching.

8. Module 1: I developed call_gemini() in Module 1 to handle Gemini API calls, retries, and token tracking. The other components were already provided. I followed the G.U.I.D.E. workflow and documented the decisions in guide-docs/, which will move to guide-history/ in the next module. I also chose not to log during retries (Option C) to avoid unnecessary console messages and keep logging under the handler's control.
Module 2: I worked on the RAG implementation in Module 2, while Module 1 covered the Gemini API call. I developed three functions: split_into_rules() to divide the handbook into 12 rules, search() to find the top 5 relevant rules, and found_rule_ids() to remove fake rule IDs. The remaining components, including downloading, embeddings, ChromaDB, handler, and tests, were already provided. All design decisions were approved without rejecting any recommendations. I followed the workflow from requirements and planning to coding, testing, and completion.
Module 3a: The project has three completed modules: Module 1 (Gemini call), Module 2 (handbook search), and Module 3a (claims tool). I developed the handler, Gemini client, and FastAPI in Module 1; handbook search, ChromaDB, and citations in Module 2; and the claims tool and MCP server in Module 3a. The chat page, employee CSV, handbook data, tests, and expense CSV were already provided. One recommendation I rejected was sorting handbook rules by recency. Instead, we chose relevance-based sorting because handbook rules do not expire with time.