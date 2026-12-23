---
topic: LLM Basics
full_name: Large Language Models
description: How large language models work, explained with everyday analogies.
topic_order: 1
stage: models
---

# LLM Basics

![LLM Basics: a classroom of students, a grandma on a video call, a jeweler and a hiring office](images/llm-00-banner.jpeg)

## What Is an LLM?

<!-- description: What a large language model is, explained with a simple analogy and a clear technical definition. -->

![A small kitten student answering questions instantly, with a thought bubble full of mysterious memory tricks](images/llm-01-smart-8th-grader.jpeg)

Think of an LLM as the smartest 8th grader in the world. Ask them anything from day 1 of school through 8th grade (history dates, grammar rules, basic algebra) and they'll answer effortlessly in seconds.

Nobody knows exactly how they remember it all. Maybe they have a photographic memory, or maybe they link every fact to something they love. If we knew the technique, we'd all be the smart ones, or nobody would be.

LLMs are similar. What a model knows is spread across billions of numbers, and even the people who build it can't fully explain how a particular fact is stored or recalled. Studying this is a research field of its own, called interpretability.

> [!NOTE]
> **Technical definition:** A large language model (LLM) is a neural network trained on a very large amount of text to predict the next token (a word or part of a word) in a sequence. By repeating that prediction, it can answer questions, summarize, translate and write code. "Large" refers to its size: billions of learned numbers, called parameters.

## Pretraining

<!-- description: How LLMs learn from huge amounts of text during pretraining, and why that creates a knowledge cutoff. -->

Before the student can answer anything, they go to school. For an LLM, school is pretraining. The model reads an enormous amount of text, like books, websites and code, and learns by guessing the next word, over and over, billions of times. Along the way it picks up grammar, facts and patterns of reasoning.

School has a last day. Anything that happened after it isn't in the model's memory. That date is the model's knowledge cutoff.

> [!NOTE]
> **Technical definition:** Pretraining is the first and largest stage of training. The model is shown text with the next token hidden and adjusts its parameters to make the correct token more likely. This is called self-supervised learning: no human labels are needed, because the text itself provides the answers.

## Fine-Tuning

<!-- description: What fine-tuning is, how it makes a pretrained LLM helpful, and why it changes behavior more than knowledge. -->

![A parent teaching a kid to write neatly, with a messy exam sheet beside a neat one](images/llm-02-handwriting-lessons.jpeg)

The smart kid is brilliant but never gets good exam scores. When you ask the teachers why, they show you the exam sheets and ask you to read them. You can't: the handwriting is terrible. So you sit with the kid and take some time to teach them a neater way to write, so everyone can understand their answers.

That's fine-tuning. A freshly pretrained model knows a lot but isn't good at answering helpfully. It may ramble, ignore the question or just keep writing. Fine-tuning trains it further so it responds clearly, follows instructions and behaves safely.

> [!NOTE]
> **Technical definition:** Fine-tuning continues training a pretrained model on a smaller, carefully chosen dataset. Common kinds are supervised fine-tuning (SFT), which uses example prompts paired with good responses, and preference tuning such as RLHF (reinforcement learning from human feedback), where human ratings teach the model which answers people prefer.

> 💡 Fine-tuning mostly changes how the model answers, not what it knows. The handwriting lessons didn't teach any new subjects. To give a model new facts, use RAG instead (see What LLMs Can't Do Alone).

## Training vs. Inference

<!-- description: The difference between training an LLM and running it (inference), compared side by side. -->

If pretraining and fine-tuning are the school years, inference is exam day.

|  | Training (school) | Inference (exam day) |
| --- | --- | --- |
| What happens | The model learns, and its parameters change | The model answers, and its parameters stay fixed |
| How often | Once, then occasionally for a new version | Every time someone asks a question |
| Effort | Weeks or months on thousands of specialized chips | Seconds per answer, paid for by the token |
| Who does it | The AI company | You, every time you send a message |

Answering questions doesn't change the model. A company may use conversations to train a future version, depending on its data policy, but the model you're talking to stays the same.

> [!NOTE]
> **Technical definition:** Training adjusts the model's parameters, typically with gradient descent, to reduce its prediction error on training data. Inference runs the trained model forward with its parameters fixed to produce output for a new input.

## Prompts: System and User Messages

<!-- description: What system, user and assistant messages are, and why a new chat starts with a blank slate. -->

![An exam paper with instructions at the top, a question below and the student's answer underneath](images/llm-03-exam-paper.jpeg)

Every exam paper has instructions at the top and questions below them. A prompt works the same way.

| Part of the exam paper | Message type | Who writes it | Example |
| --- | --- | --- | --- |
| Instructions at the top | System message | The app's developer | "You are a support assistant for Acme. Answer politely. Never share account numbers." |
| The question | User message | The person using the app | "How do I reset my password?" |
| The answer | Assistant message | The model | "Go to Settings, then Security…" |

The system message applies to the whole conversation, so that's where the rules go.

In a chat, the whole exam paper is sent again with every new question: the instructions, every earlier question and every earlier answer. That's how the model "remembers" the conversation, and why long chats eventually run out of room (see Context Window).

> [!NOTE]
> **Technical definition:** A prompt is the full input sent to a model in one request. Chat models receive it as a list of messages, each with a role: system, user or assistant. The model is stateless, so each request must include the whole conversation that the model should take into account.

> ⚠️ A new chat is a fresh exam paper. The model doesn't remember earlier conversations unless the app saves them and adds them to the paper.

## Knowledge Cutoff and Hallucinations

<!-- description: Why LLMs don't know recent events, why they sometimes make things up, and how to reduce hallucinations. -->

![A confident 8th grader explains prefixes and suffixes on the board while a math teacher waits for an answer about derivatives](images/llm-15-derivatives-mixup.jpeg)

Our smart 8th grader has one weakness. A 12th-grade math teacher walks in and asks: "Can you explain derivatives?" They haven't learned calculus yet, so they don't know what a mathematical derivative is. Instead of staying silent, they latch onto the only meaning of the word they know from 8th-grade English class, word derivation, and confidently explain how adding prefixes and suffixes forms new words.

That's how an LLM often behaves when it's pushed past its training. Rather than admit it doesn't know, it grabs familiar patterns from the prompt and builds a fluent, confident answer that misses the mark. Two limits are at work here:

- **Knowledge cutoff:** the student finished school on a certain date. Ask about anything after it, like yesterday's news, this year's prices or a product's latest version, and they don't know, because it was never taught.
- **Hallucination:** when the student doesn't know, they rarely stay silent. Just as they explained "derivatives" with prefixes and suffixes, the model produces a confident, fluent answer that's wrong. It can invent facts, quotes, citations and links.

Hallucinations happen because the model was trained to produce likely-sounding text, not to check facts. An invented answer that sounds right can still be the most likely next words (see Predicting the Next Token).

> [!NOTE]
> **Technical definition:** The knowledge cutoff is the date of the most recent data in a model's training set. A hallucination is output that is fluent and plausible but factually wrong, or not supported by the input the model was given.

To reduce hallucinations:

- Give the model the facts it needs in the prompt (RAG).
- Tell it to say "I don't know" when the answer isn't in what you gave it.
- Lower the temperature for factual tasks (see Temperature, Top-K and Top-P).
- Check important facts against a source.

## What LLMs Can't Do Alone

<!-- description: The gaps an LLM can't fill on its own, and how RAG, tools, agents and memory fill them. -->

![The student answering a hard question with an open book, a calculator, a phone and a notebook nearby](images/llm-04-open-book.jpeg)

The smart kid only knows what they learned up to 8th grade. But hand them a book that has the answers, even if it's beyond 8th-grade level, and they can most likely answer your questions. That's RAG (Retrieval-Augmented Generation): when a user asks a question, the system finds the right documents and gives them to the LLM along with the question.

Other gaps are filled the same way, by handing the student the right tool:

| On its own, an LLM can't… | So you hand it… | Called |
| --- | --- | --- |
| Know anything after its cutoff, or what's in your private documents | The right pages from the right book | RAG |
| Reliably do long, exact arithmetic | A calculator | Tool use (function calling) |
| Check today's news, prices or weather | A phone with internet access | Web search, APIs |
| Take actions, like sending an email or booking a flight | Permission to use other apps | Agents |
| Remember you between conversations | A notebook to carry between exams | Memory |

> [!NOTE]
> **Technical definition:** These are ways of extending an LLM with outside systems. RAG retrieves relevant documents and adds them to the prompt. With tool use, the model outputs a structured request (for example, to call a calculator or an API), the application runs it, and the result goes back into the prompt. An agent repeats this loop, choosing tools step by step until a task is done. Memory stores information outside the model and adds the relevant parts to later prompts.

> 💡 To see how RAG works step by step, read the RAG guide: [ADD YOUR RAG GUIDE LINK]

## Predicting the Next Token

<!-- description: How LLMs write one token at a time, explained with a grandma's recipe call. -->

![Grandma on a video call guiding someone through cooking one step at a time, with no recipe card in sight](images/llm-05-grandma-video-call.jpeg)

All this thinking about 8th grade reminds you of a dish your grandparents made every time you visited them during the summer. Now you're craving it badly.

You video-call your grandmother and beg her for the recipe. She agrees, but only to guide you through cooking it live on the call. No writing it down. She's confident you aren't the smart kid from earlier, so you'll forget what she told you and forever believe you can't beat her version.

Did you warn her in advance that you'd be cooking? No. Did you see her holding a recipe card? No. She pulled it from memory and told you one step at a time, based on what she'd already said and what should come next: "Heat the oil." "Now the onions." "Wait until they turn golden."

LLMs write the same way. They predict the next token based on your question and everything written so far. Then they add that token and predict the next one. They don't write the whole answer first and then read it out.

That explains a few things you'll notice:

- **Answers appear word by word.** The model sends each token as soon as it's chosen. This is called streaming.
- **An early mistake carries through.** If grandma says "add sugar" when she meant salt, every next step builds on it.
- **Longer answers take longer and cost more.** Each token is one more step.

> [!NOTE]
> **Technical definition:** LLMs generate text autoregressively. At each step, the model outputs a probability for every token in its vocabulary. One token is chosen, appended to the input, and the process repeats until the model produces a stop token or reaches a length limit.

## Temperature, Top-K and Top-P

<!-- description: How temperature, top-k and top-p control which word an LLM picks next, with one simple example. -->

![A phone showing a dinner invite, with a calm person picking a sensible reply and an angry person picking an odd one](images/llm-06-text-reply-mood.jpeg)

At each step, the model doesn't have just one next token in mind. It has a list of candidates, each with a probability. Temperature, top-k and top-p decide how it picks from that list.

Say a friend texts you: "Want to grab dinner tonight?" Here are your possible replies, ranked by how sensible they are:

| Reply | Probability |
| --- | --- |
| "Sure!" | 50% |
| "Maybe" | 25% |
| "Can't tonight" | 15% |
| "Only if it's tacos" | 9% |
| "I'm a pineapple" | 1% |

A real model does this for each token, not for whole replies, but the idea is the same.

### Temperature: Your Mood

There's a saying we all know: don't make drastic decisions when you're angry. When you're angry, ideas you'd normally reject as unreasonable suddenly seem like good solutions.

Temperature works like your mood:

- **Low temperature (calm, close to 0):** the sensible option almost always wins. You reply "Sure!"
- **High temperature (angry):** the gap between options shrinks, so odd replies like "I'm a pineapple" get a real chance.

A high temperature makes the model more creative, which can help with poetry, stories and brainstorming. For tasks that should be accurate and consistent, like facts, code or pulling data from documents, keep the temperature close to 0.

### Top-K: Your Go-To Replies

Some people only ever reply with one of their few go-to answers. Top-k works the same way: the model considers only the k most likely tokens and ignores the rest.

With k = 3, only "Sure!", "Maybe" and "Can't tonight" are considered. Their chances are rescaled to add up to 100% (about 56%, 28% and 17%), and tacos and pineapples are out entirely.

The catch: top-k always keeps exactly k options, whether the answer is obvious or wide open.

### Top-P: Enough Options to Be Fairly Sure

Top-p, also called nucleus sampling, adds options from the top of the list until together they cover a share p of the probability.

With p = 0.9, the model adds "Sure!" (50%), "Maybe" (25%) and "Can't tonight" (15%). That makes 90%, so it stops there.

Here that gives the same three options as top-k, but top-p adapts. If your friend asks "Is today Monday?" and "Yes" has a 97% probability, top-p 0.9 keeps only "Yes". When many answers are reasonable, it keeps more of them.

### Putting Them Together

For each token, the model:

1. Scores every candidate.
2. Reshapes the chances using the temperature.
3. Cuts the list down using top-k or top-p.
4. Picks one at random from what's left, weighted by the chances.

| Task | Temperature | Why |
| --- | --- | --- |
| Facts, code, extracting data | 0–0.3 | The same sensible answer every time |
| Everyday chat | About 0.7 | Natural, but not random |
| Brainstorming, poems, stories | 0.8–1.0 or higher | More variety |

These are rules of thumb. Ranges differ between providers, so check the model's documentation.

> [!NOTE]
> **Technical definition:** These are sampling parameters. Temperature divides the model's raw scores (logits) before they're turned into probabilities: below 1 sharpens the distribution, above 1 flattens it, and 0 means always picking the top token (greedy decoding). Top-k keeps only the k most probable tokens. Top-p keeps the smallest set of tokens whose probabilities add up to at least p.

> 💡 Adjust either temperature or top-p, not both. They control similar things, so changing both makes the results hard to predict.

> ⚠️ A temperature of 0 makes answers much more consistent, but not always identical.

## Tokens

<!-- description: What tokens are, why LLMs count and charge by tokens, and how much text a token holds. -->

![A jeweler's counter with big plain gold pieces and small intricate pieces, all priced at $50](images/llm-07-jeweler-pieces.jpeg)

Imagine you're a jeweler, and you want a promotion that gets everyone's attention: "Any piece, $50!"

That's easier said than done. You sell both plain gold coins and intricately cut jewelry. If every piece weighed the same, you'd lose money on the intricate designs, because they take far more labor, time and effort than a plain coin. So instead of making every piece the same size, you make them different weights depending on how complex they are. Every piece still costs $50, but a plain piece is big and an intricate piece is small. A customer who wants a lot of intricate work simply buys more pieces.

Tokens work the same way. Text sent to an LLM isn't always plain prose, and numbers or JSON take more work for the model to process than ordinary sentences. So instead of charging per word or character, LLM companies charge per token, and each token costs about the same for the model to process. Tokens come in different sizes:

- **Common words** are usually one token, like "the" or "apple".
- **Rare or long words** are split into several tokens.
- **Numbers, code, JSON and many non-English languages** use more tokens per word.

As a rule of thumb, an English token is about ¾ of a word, so 100 tokens is roughly 75 words.

> [!NOTE]
> **Technical definition:** A token is the basic unit of text a model reads and writes. A tokenizer splits text into tokens from a fixed vocabulary, usually with a subword method such as byte-pair encoding (BPE), and maps each token to an ID number. The model only ever works with these IDs.

Tokens matter for two reasons:

- **Cost:** you pay for the tokens you send (input) and the tokens you get back (output). Output tokens usually cost more.
- **Space:** tokens are also how the context window is measured.

Try it yourself: [OpenAI tokenizer](https://developers.openai.com/api/docs/tokenizer)

## Context Window

<!-- description: What an LLM's context window is, and what happens when you send too much or too little. -->

![A five-seat car with a driver and a friend giving directions, and four family members at the airport, one of whom can't fit](images/llm-08-car-airport.jpeg)

You've perfected grandma's recipe and called to tell her. She's flabbergasted, and now your parents and grandparents are flying in to taste it.

You can drive, but you don't know the route to the airport, so you ask a friend to sit in the passenger seat and guide you. Now count: you, your friend, and four family members to pick up. That's six people, and your car seats five. Someone has to stay behind.

An LLM has the same kind of limit, called the context window. Everything takes a seat. Your friend giving directions is your input, like instructions, documents and chat history. The family you're picking up is the answer.

- **Too much input:** bring too many people along for the ride and there's no room for everyone you came to pick up. The answer gets cut off.
- **Too little input:** drive alone and you might never find the airport. The model doesn't have the context it needs to answer well.

> [!NOTE]
> **Technical definition:** The context window is the maximum number of tokens a model can process in a single request, counting both input and output. Anything beyond it has to be cut, summarized or left out. Sizes vary widely between models, so check the model's documentation.

> 💡 Bigger context windows hold more, but models can still miss details buried in the middle of a very long input. This is called "lost in the middle", and it's one reason RAG sends only the most relevant pieces.

## Embeddings

<!-- description: How embeddings turn words into numbers that capture meaning, so similar ideas land close together. -->

![An alien holding up a picture of a glass of water so its meaning is understood](images/llm-09-alien-water.jpeg)

Say you've perfected every human language. An alien lands in your backyard and says: "bIQ." You've never heard it. You freeze, it stares, and a few minutes later it collapses. First contact, ruined.

A week later, a second alien knocks. Same word, but this time it holds up a picture: a glass of water. You didn't know the word, but the moment you saw the meaning, you understood. (Fun fact: "bIQ" really is the Klingon word for water.)

Words are just labels; what matters is what they mean. Keyword search (Ctrl+F) only matches letters, so it fails both ways:

- Different words, same meaning: search "sad" and miss upset or heartbroken.
- Same word, different meanings: the apple you eat and the Apple Watch look identical.

Embeddings are the picture card. An embedding model turns text into a list of numbers (a vector) that captures its meaning. Think of it as a map of meaning: texts that mean similar things land close together, even with no words in common.

- "Gift me an Apple Watch" ↔ "I'd love a smartwatch": neighbors
- "Gift me an Apple Watch" ↔ "An apple a day": far apart, despite sharing "apple"

At question time, the question becomes a vector too, and RAG looks for the closest chunks, usually by cosine similarity (how closely two vectors point in the same direction).

> [!NOTE]
> **Technical definition:** An embedding is a dense vector of numbers that represents a token or a piece of text, arranged so that similar meanings sit close together. Inside an LLM, the first layer looks up each token ID in an embedding table, and those vectors are learned during training. Separate embedding models produce one vector for a whole passage, which is what RAG uses for search.

Inside an LLM, each token's embedding is its row in the facts table that the next lessons use.

## Parameters

<!-- description: What an LLM's parameters are, explained as hiring rubrics, and what a parameter count tells you. -->

![The same applicant spreadsheet scored with two rubrics: one for a delivery person, one for an accountant](images/llm-10-hiring-rubrics.jpeg)

Imagine an assistant hands you a spreadsheet of applicants with fixed columns: experience, local, age, expertise and driving. A candidate's facts never change. But when you're hiring a delivery person, your scoring rubric puts heavy weight on driving and youth and zero weight on accounting. When you're hiring an accountant, you use a different rubric that weights experience and expertise heavily and sets driving to zero.

An LLM works the same way. Every token has a fixed set of facts (its embedding), and the model holds thousands of specialized scoring rubrics learned during training. Depending on the surrounding words in your prompt, the right rubric lights up and scores those same facts for the role the sentence actually needs.

The numbers in all these rubrics, along with the embeddings themselves, are the model's parameters. They're learned in school (training) and stay frozen on exam day (inference).

> [!NOTE]
> **Technical definition:** Parameters are the learned numbers (weights and biases) inside the neural network, including the embedding table, the attention weight matrices and the feed-forward layers. Their values are set during training and fixed during inference. A model's size is usually given as its parameter count, such as 70 billion parameters. More parameters can capture more nuance, but they make the model slower and more expensive to run.

## Attention

<!-- description: How self-attention uses queries, keys and values to give each word the right meaning in context. -->

![A job description matched against two resumes, with 95% going to one candidate and 5% to the other](images/llm-11-attention-hiring-office.jpeg)

Think of attention as an automated hiring office where every word in a sentence acts as both a hiring manager and a candidate at the same time. It uses three pieces of information:

| Component | Hiring analogy | What it holds |
| --- | --- | --- |
| Query (Q) | The job description | What the role is looking for: "Need a valid license, young and active, local" or "Need 5+ years of tax experience" |
| Key (K) | The candidate's resume headline and tags | A searchable summary of what the candidate offers: "Has license, age 24, lives nearby". Not their whole life story, just the traits used for matching |
| Value (V) | The candidate's actual work | What the candidate brings once hired: delivering packages on time, or filing clean financial audits |

Under the hood, the model uses three separate sets of frozen rubrics (written W<sub>Q</sub>, W<sub>K</sub> and W<sub>V</sub>) to produce each candidate's Key and Value, and each role's Query, from the same facts table.

### Step by Step: Hiring for the Right Role

Two candidates apply:

- **Alex:** driving = 1.0, active = 0.9, accounting experience = 0.1
- **Priya:** driving = 0.1, active = 0.4, accounting experience = 1.0

Now you open the delivery person role.

1. **Compare the Query with every Key.** The delivery job description is scored against each resume:
    - Query · Alex's Key: strong match (driving and active line up). Score = 3.0
    - Query · Priya's Key: weak match (delivery doesn't need accounting). Score = 0.0
2. **Turn scores into percentages (softmax).** The scores become attention weights that add up to 100%: Alex 95%, Priya 5%.
3. **Blend the Values.** Instead of hiring just one person, attention mixes their actual work according to those percentages:

$$\text{Output} = 0.95 \times \text{Alex's Value} + 0.05 \times \text{Priya's Value}$$

Alex's delivery skills dominate the result, and Priya's accounting skills are nearly zeroed out.

### Now Switch the Role to Accountant

The facts table hasn't changed. Alex and Priya still have exactly the same Keys and Values.

Only the Query (the job description) changes, and it now asks for accounting experience. Priya's Key scores 3.2 and Alex's scores 0.0. Softmax flips the weights to about 96% Priya and 4% Alex, so the output pulls in Priya's accounting work instead.

### Why This Handles Context

In a real sentence like "I bought apple phone today":

- "phone" sends a Query: "I'm an electronics noun. Who's describing me?"
- "apple" offers a Key: "I can be a fruit or a tech brand."
- "phone"'s Query matches the tech side of "apple"'s Key, so attention pulls in that meaning. "apple" now means the iPhone maker before the next layer even sees it.

> [!NOTE]
> **Technical definition:** Self-attention computes, for each token, a weighted average of every token's value vector. The weights come from comparing that token's query vector with every key vector, dividing by the square root of the vector size, and applying softmax. In LLMs, a token can only attend to tokens before it (causal attention), since the words after it haven't been written yet.

$$\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{QK^\top}{\sqrt{d_k}}\right)V$$

## Transformers

<!-- description: What a transformer is and how its stacked layers of attention build up meaning, explained simply. -->

![Several hiring managers interviewing in parallel across stacked rounds, with each round passing updated notes to the next](images/llm-12-transformer-rounds.jpeg)

A transformer takes the hiring office from Attention and repeats it in rounds:

- **Many managers at once (multi-head attention):** in each round, many hiring managers work side by side, each with their own rubric. One might look at grammar ("Which noun does this verb belong to?"), another at meaning ("Is 'apple' a fruit or a brand?").
- **Updating the facts (feed-forward step):** after each round of hiring, every word updates its own facts using what it just gathered.
- **Many rounds (layers):** the updated facts go into the next round. After dozens of rounds, "apple" in "I bought apple phone today" no longer just means "apple". It means "the tech brand of a phone I bought."
- **The final step:** from the last round, the model scores every possible next token. That's the candidate list from Temperature, Top-K and Top-P.

> [!NOTE]
> **Technical definition:** The transformer is the neural network architecture behind almost all modern LLMs, introduced in the 2017 paper "Attention Is All You Need". An LLM is a stack of transformer layers. Each layer has multi-head self-attention and a feed-forward network, joined by residual connections and normalization. The last layer outputs a score (logit) for every token in the vocabulary.

## Types of Models

<!-- description: Chat, reasoning, multimodal, open-weight and closed LLMs compared, and when to use each. -->

![A classroom of different students: one answering right away, one using scratch paper, one reading a chart, one heading home and one at the front desk](images/llm-13-classmates.jpeg)

Think of these as classmates: same school, different students.

| Type | The classmate | What it means | Good for |
| --- | --- | --- | --- |
| Chat model | Answers out loud right away | Replies immediately, tuned to follow instructions | Everyday questions, writing, summaries |
| Reasoning model | Works it out on scratch paper first | Spends extra tokens thinking step by step before the final answer | Math, coding, planning; slower and costs more |
| Multimodal model | Can also read diagrams, photos and charts, and sometimes listen | Takes images, audio or video as well as text | Screenshots, scanned documents, charts |
| Open-weight model | A student you can bring home | You can download it, run it on your own servers and fine-tune it | Privacy, control, customization |
| Closed model | Only available through the school's front desk | You use it through the company's app or API | Strong results with nothing to host |

These overlap: one model can be multimodal, a reasoning model and open-weight at the same time.

> [!NOTE]
> **Technical definition:** A chat model is fine-tuned to follow instructions in a conversation. A reasoning model is trained, often with reinforcement learning, to generate intermediate reasoning before its final answer. A multimodal model converts images, audio or video into the same kind of embeddings as text, so it can process them together. An open-weight model's parameters are published for anyone to download; a closed model's are kept private and accessed through an API.

> 💡 "Open" usually means open weights. You get the trained model, but not necessarily the data or code used to train it.

## How It All Fits Together

<!-- description: The whole journey of a question through an LLM, from prompt and tokens to attention and the final answer. -->

![A question flowing through tokens, embeddings, transformer rounds and token picking to become an answer, one token at a time](images/llm-14-how-it-fits.jpeg)

You type a question (the user message) under the app's rules (the system message). The whole exam paper is split into tokens, and it has to fit in the context window along with the answer.

Each token becomes an embedding, then passes through the transformer's rounds, where attention mixes in context from the other words. At the end, the model scores every candidate for the next token, and temperature, top-k and top-p pick one. Then it repeats, one step at a time like grandma on the video call, until the answer is complete.

Everything the model knows came from school (pretraining) and its handwriting lessons (fine-tuning), up to its knowledge cutoff. For anything newer or private, hand it the book: that's RAG.
