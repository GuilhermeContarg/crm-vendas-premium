# CRM de Vendas - Project Overview for AI Agents

This document provides context for AI agents (like Jules) to understand the architecture and conventions of the "CRM de Vendas" project.

## Project Description
A sales management CRM (Customer Relationship Management) system designed for simplicity and efficiency. It allows tracking leads, deals, tasks, and sales performance.

## Tech Stack
- **Frontend**: React (with TypeScript)
- **Build Tool**: Vite
- **Styling**: Vanilla CSS (Tailored Design System)
- **Backend/Database**: Firebase (Firestore, Authentication, Hosting)
- **State Management**: React Hooks (useState, useEffect) and Context API (if applicable)
- **Charts**: Recharts
- **Icons**: Lucide-React
- **Date Handling**: date-fns
- **Drag & Drop**: @dnd-kit

## Directory Structure
- `/src`: Core application code
  - `/domain`: Business logic, types, and domain models.
  - `/features`: Feature-based modules (Leads, Deals, Dashboard, etc.).
  - `/integrations`: External service integrations, primarily Firebase configuration and services.
  - `/shared`: Reusable components, hooks, utilities, and assets used across multiple features.
  - `/styles`: Global CSS variables, design tokens, and base styles.
- `/public`: Static assets.
- `/docs`: Documentation (if any).

## Development Guidelines
- **Premium Design**: The application prioritizes a high-end visual aesthetic (glassmorphism, subtle animations, Inter typography).
- **Component-Driven**: Development should follow a modular approach, keeping components focused and reusable.
- **Firebase First**: Data persistence is handled via Firestore. Ensure security rules and efficient queries are maintained.

## Key Files
- `index.html`: Main entry point.
- `src/main.tsx`: React bootstrapping.
- `src/App.tsx`: Main application layout and routing logic.
- `firebase.json` / `firestore.rules`: Firebase configuration and security rules.
