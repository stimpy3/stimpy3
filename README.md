<p align="center">
  <img src="./assets/header.svg" width="840" alt="Hello, I'm Sohan Bhadalkar. A small pixel fox sits beside the name." />
</p>

<p align="center">
  <b>Full stack developer working on AI/ML.</b><br />
  I build web and mobile apps, and the models and retrieval behind them.
</p>

<p align="center">
  <img src="./assets/about.svg" width="840" alt="Full stack developer, AI/ML. B.Tech in Computer Engineering with Honours in Data Science, 2023 to 2027, CGPA 9.64 out of 10, K. J. Somaiya College of Engineering, Mumbai. Worked at Percipere (AI/ML) and MeshCraft (web). Based in Thane, Maharashtra, India." />
</p>

<h2><img src="./assets/projects.svg" width="840" alt="Projects" /></h2>

<h3><img src="./assets/icon-lucent.svg" width="80" align="center" alt="" />&nbsp; <a href="https://github.com/stimpy3/Lucent">Lucent</a></h3>

**A voice agent for debt-collection calls that hears distress and hands the call to a person.**<br />
`Python` `PyTorch` `FastAPI` `Next.js` `LangGraph` `Sarvam AI` `Ollama` `PostgreSQL`

- Listens to how a borrower sounds, not what they say, and updates every second. The agent, Ava, speaks Hindi and English and changes her tone to match.
- Our GRU on top of emotion2vec+ caught 89.2% of distress calls (83 of 93), with 21.1% wrong handoffs. The test used practice calls in four languages, from people the model had never heard.
- A safety latch in plain code stops all pressure once distress is heard: 0 rule breaks in 100,000 generated calls.
- Built with team ReBased for the Perfios × Techfest IIT Bombay finals, Dec 2026.

<h3><img src="./assets/icon-neerrikshan.svg" width="80" align="center" alt="" />&nbsp; <a href="https://github.com/stimpy3/NeerRikshan">NeerRikshan</a></h3>

**Flags Himalayan glacial lakes at risk of outburst floods.**<br />
`Python` `PyTorch` `Google Earth Engine` `FastAPI` `React` `MapLibre` `AWS`

- Measures 867 lakes every year across 7 years of Sentinel-2 imagery with a U-Net (0.906 IoU, against 0.349 for an MNDWI baseline).
- Puts a 95% confidence interval on every trend: 152 of 850 lakes show a statistically significant change.
- Ranks growing lakes by the people and hydropower downstream, on a dashboard with a 3D exposure map and flood paths.
- Runs itself once a year with EventBridge and ECS Fargate, served through S3, CloudFront and Lambda.

<h3><img src="./assets/icon-medscan.svg" width="80" align="center" alt="" />&nbsp; <a href="https://github.com/stimpy3/MedScan">MedScan</a></h3>

**Scan a medicine or a prescription, then ask about it.**<br />
`React Native` `Node.js` `MongoDB` `Groq` `Vision LLMs` `RxNorm`

- Finds substitutes using RxNorm and WHO ATC data, across 250K+ medicines and 370K+ verified drug records.
- A vision LLM reads prescriptions and labels, then a chat assistant answers with intent classification and multi-turn context.

<h3><img src="./assets/icon-echoes.svg" width="80" align="center" alt="" />&nbsp; <a href="https://github.com/stimpy3/Echoes">Echoes</a></h3>

**Memories pinned to the place they happened.** [Open the live app](https://echoes-nine-kappa.vercel.app/)<br />
`React` `Node.js` `MongoDB` `Redis` `Socket.IO` `BullMQ` `MapLibre` `Cloudinary`

- Real-time 1:1 chat with Socket.IO, using Redis so it works across several servers.
- Recommends moments with K-Means and geospatial search, and matches shared ones by image, place and time.
- Image embeddings run as BullMQ background jobs, with retries.

<h2><img src="./assets/experience.svg" width="840" alt="Experience" /></h2>

**AI/ML Intern, Percipere** · Jun 2026 – Jul 2026

- Built an LLM web-search pipeline that cut the cost per query by about 80% against GPT-5's built-in web search.
- Built a RAG pipeline with no vector database, using BM25/TF-IDF and MiniLM-L12 reranking: 82% Recall@5, 0.89 RAGAS faithfulness and under 250 ms p95 retrieval.
- Built a system that spots change requests by comparing SAP Statements of Work with meeting transcripts.
- Designed a dashboard, REST APIs and database schema for tracking token usage.

**Web Development Intern, MeshCraft** · Dec 2025 – May 2026

- Built React frontends and Node.js/Express services for company and client projects.
- Built a voice assistant that talks to farmers on live phone calls, with Exotel and Sarvam AI, in 7+ Indian languages.
- Deployed the frontend on AWS S3 and CloudFront, and a 2D-to-3D floorplan model on EC2.

<h2><img src="./assets/skills-title.svg" width="840" alt="Skills" /></h2>

<p align="center">
  <img src="./assets/skills.svg" width="840" alt="Languages: Python, C++, JavaScript. Web and backend: React, React Native, Node.js, Express, FastAPI, Socket.IO, Redis, BullMQ. Data and cloud: PostgreSQL, pgvector, MongoDB, MySQL, AWS, Docker, Git, CI/CD, Google Earth Engine. LLM and GenAI: RAG, QLoRA, distillation, LangChain, LangGraph, Hugging Face, Ollama, speech. Retrieval and ML: PyTorch, hybrid search, reranking, Qdrant, RAGAS, U-Net, K-Means." />
</p>

<h3><img src="./assets/fox-connect.svg" width="840" alt="Let's talk" /></h3>

<p align="center">
  <a href="https://www.linkedin.com/in/sohan-bhadalkar-7304692b8/"><img src="./assets/card-linkedin.svg" width="49%" alt="LinkedIn" /></a>
  <a href="mailto:sohanbhadalkar@gmail.com"><img src="./assets/card-email.svg" width="49%" alt="Email" /></a>
</p>
