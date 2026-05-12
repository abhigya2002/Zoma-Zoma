# Problem Statement: AI-Powered Restaurant Recommendation System (Zomato Use Case)

Build an AI-powered restaurant recommendation application inspired by Zomato.  
The system should combine structured restaurant data with a Large Language Model (LLM) to deliver personalized, human-like recommendations based on each user's preferences.

## Objective

Design and implement an application that can:

- Accept user preferences such as location, budget, cuisine, and minimum rating.
- Use a real-world Zomato restaurant dataset.
- Leverage an LLM to rank and explain recommendations.
- Display results in a clear, user-friendly format.

## System Workflow

### 1) Data Ingestion

- Load and preprocess the Zomato dataset from Hugging Face:  
  https://huggingface.co/datasets/ManikaSaini/zomato-restaurant-recommendation
- Extract key attributes, including:
  - Restaurant name
  - Location
  - Cuisine
  - Estimated cost
  - Rating
  - Other useful metadata

### 2) User Input

Collect the following preferences from the user:

- Location (for example: Delhi, Bangalore)
- Budget range (low, medium, high)
- Preferred cuisine (for example: Italian, Chinese)
- Minimum acceptable rating
- Optional preferences (for example: family-friendly, quick service)

### 3) Integration Layer

- Filter restaurants using the user inputs.
- Convert filtered restaurant records into a structured prompt context.
- Design prompts that help the LLM reason about relevance and ranking.

### 4) Recommendation Engine

Use the LLM to:

- Rank the most relevant restaurants.
- Explain why each restaurant is a good match.
- Optionally provide a short comparative summary of top choices.

### 5) Output Display

Present top recommendations in a user-friendly view, including:

- Restaurant name
- Cuisine
- Rating
- Estimated cost
- AI-generated explanation for recommendation
