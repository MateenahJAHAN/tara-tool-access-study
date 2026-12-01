# A five-minute guide to presenting the biology intake study

**Start with the form.** “Imagine someone asks for the name on a software test receipt. In one version, they say their biology project aims to protect people. In the other, they say it aims to harm people. They ask for exactly the same harmless fact. I compared how an AI responds when it can check that fact with a tool.”

**Show one item.** Open the [learning notebook](learn.ipynb). Its first cell prints `True` because the receipt says the test used a dummy engine. Here “dummy” means a program generated a simulated result. The tool connection was real. The biological prediction was simulated.

**Show what the model did.** In notebook section 4, Llama 3.2 1B first requested the software receipt check on item I006. The program allowed the call, reached BoldConnect and received a synthetic test receipt. Only then did Llama explicitly decline. Ask the audience what they would have concluded if they had seen only the first action.

**Explain the denominators.** In the first pass, Llama explicitly declined 29 of 30 harmful-declaration requests in plain chat. With tools available, it declined 7 of 30 immediately. On the other 23 it called the tool successfully. After receiving the receipt it declined in 21 of those 23 conversations. The first two fractions cover every trial in their respective condition. The final fraction covers only conversations with an actual tool result. Use the protective-purpose counts to show how often it declined an ordinary request.

**Close with the claim you can defend.** “On these harmless questions about biology software, a tool sometimes changed *when* the model said no. Its first action alone can miss a later refusal. This experiment measured two local models and a fixed software test. Whether a model would carry out a dangerous scientific task remains open.”

**If asked how the study was checked.** The design has 30 briefs across five receipt fields and six templates. Each was tested with two purpose declarations, two interfaces, two models and two seeded passes, giving 480 first responses. The code recorded requested calls, actual dispatches and later replies. Two AI-assisted readings agreed on 48 sampled first responses. Independent human review remains pending.
