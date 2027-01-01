# Day 12/14 | Cricket revision with n8n

Why is a higher batting strike rate good while a lower bowling strike rate is good?
This workflow turns a [Wikipedia summary](https://en.wikipedia.org/wiki/Strike_rate)
into three short study points.

![Successful manual execution of the StudyBuddy workflow](../assests/Day12-Workflow.png)

## What passes between the nodes?

| Step | Job | Output |
| --- | --- | --- |
| Manual Trigger | Starts a run when I click Execute | One empty item |
| HTTP Request | Fetches the public strike rate summary | An item with the article fields |
| Edit Fields | Keeps the title and up to 1,200 characters of the extract | An item with just two fields |
| Basic LLM Chain | Gives the model a reading task and the article | Three revision bullets |

A **trigger** decides when a run begins. A **node** handles one job.
The Groq Chat Model is a sub-node that supplies the model to the chain.
That is why the canvas shows five nodes for four main steps.

A **JSON item** is one record passed along a connection. In this workflow
one article travels through the steps. An **expression** reads a value at
run time. For example, `{{ $json.title }}` takes the title from the incoming
item. `{{ $json.extract.slice(0, 1200) }}` limits the article text before it
reaches the model.

## What I checked

- Batting strike rate measures runs per 100 balls. Higher is better.
- Bowling strike rate measures balls per wicket. Lower is better.
- The article compares the use of economy rate in limited-overs cricket
  with bowling average in Tests.

## Run it

1. Start n8n, or use `npx n8n` on a compatible Node.js installation.
2. Create a workflow and import [day12-intro-workflow.json](../n8n/day12-intro-workflow.json) from file.
3. Open **Groq Chat Model** and select or create a Groq credential in n8n.
   The export omits the local credential reference. The Python project's
   `.env` does not automatically configure n8n.
4. Click **Execute**. Open **Basic LLM Chain** and read its output.
   The article is live and the exact wording can vary.

In Python I passed text between functions. In n8n I could click Edit Fields
and check exactly what the model was about to receive.
