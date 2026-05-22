# Homepage Redesign Rules

## Task scope
Only redesign the homepage dashboard into a "求职训练总览台".
Do not redesign the whole app.

## Hard constraints
- Keep existing routing logic
- Keep existing API contracts
- Keep existing state management
- Keep existing business flows
- Do not modify other pages unless homepage depends on shared layout styles

## Design goal
The homepage should feel like:
- a training command center
- not a generic SaaS admin dashboard
- not a statistics-first backend
- not a plain card grid

## Homepage priorities
1. Pull today's best training entry to the top
2. Connect the four Agents into one clear main path
3. Add one high-value role knowledge capsule
4. Preserve visual rhythm and hierarchy
5. Favor micro-surgery over full-page chaos

## Target homepage structure
1. Hero banner
2. Asymmetric Agent card area
3. Bottom dual modules:
   - Continue last learning
   - Today’s role knowledge capsule

## Suggested components
- DashboardHeroCard
- InterviewHallCard
- ResumeAgentCard
- SearchLearningCard
- ReviewSummaryCard
- ContinueLearningCard
- KnowledgeCapsuleCard
- TrainingThemeBadge
- FollowupChainPreview

## Definition of done
- Homepage is no longer backend-like
- Homepage clearly tells the user what to learn today and where to start
- The four Agents feel like one system
- Existing app logic still works