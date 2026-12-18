# Task: Design and Build a Modern Internal Support Chatbot UI

Act as a senior UI/UX designer and experienced Nuxt 3 frontend developer.

Redesign and implement the frontend of my Internal Support Chatbot into a modern, polished, professional SaaS-style application.

The interface should feel like a combination of ChatGPT, Intercom, and Linear, while maintaining its own visual identity.

Do not build a generic Bootstrap-looking chatbot.

## 1. Design Direction

Create a clean, modern enterprise interface with:

- Minimalist design.
- Professional typography.
- Generous whitespace.
- Rounded corners.
- Subtle shadows and borders.
- Smooth transitions and micro-interactions.
- Consistent spacing.
- Responsive layouts.
- Excellent readability.

Suggested visual style:
- Background: soft off-white or light gray.
- Primary color: deep indigo or modern blue.
- Secondary colors: muted slate and gray.
- Chatbot messages: subtle neutral background.
- User messages: subtle primary-colored background.
- Accent colors for success, warning, and error states.

Use a consistent design system throughout the application.

Support both light and dark themes if practical, but prioritize a polished light theme first.

## 2. Main Application Layout

Create a three-section layout.

### A. Left Sidebar

A fixed or collapsible sidebar containing:

**Branding**
- Chatbot logo or simple icon.
- Application name: Internal Support Assistant.
- Small subtitle: Your workplace help center.

**Navigation**
- New conversation.
- Conversation history.
- Knowledge base.
- Support tickets.

**Conversation History**
- Display previous conversations.
- Show conversation titles and timestamps.
- Allow users to select an existing conversation.

**Bottom Section**
- User profile.
- Settings.
- Theme toggle.
- Help and information.

The sidebar should collapse on smaller screens.

### B. Main Chat Area

This is the primary interface.

**Welcome Screen**

When the user has not started a conversation, show:

- A welcoming heading: "How can I help you today?"
- Subtitle: "Ask me anything about your internal workflow system."
- A friendly chatbot icon or illustration.
- Suggested question cards.

Suggested questions:

1. How do I create a new request?
2. How can I check my request status?
3. How do I cancel a submitted request?
4. How can I view approval history?
5. I am experiencing a system error.
6. I need help accessing my account.

Use attractive cards with icons and short descriptions.

Clicking a card should send its corresponding question to the backend.

**Chat Messages**

Create visually distinct user and chatbot message components.

User messages:
- Right aligned.
- Rounded message bubbles.
- Display message timestamps.

Chatbot messages:
- Left aligned.
- Chatbot avatar.
- Readable response layout.
- Support multiline text, bullet points, and numbered instructions.
- Display timestamps.

Additional chatbot information:
- Optional intent classification label.
- Optional confidence score.
- Response language indicator.

These technical details should be hidden by default and available in an expandable developer/debug section.

**Typing Indicator**

Show a subtle animated typing indicator while waiting for the backend response.

**Message Input**

Create a modern message composer at the bottom.

Include:
- Multiline text input.
- Send button.
- Enter to send.
- Shift + Enter for a new line.
- Disabled state while sending.
- Character limit.
- Placeholder: "Ask me anything about the internal system..."

Support Khmer Unicode input.

### C. Optional Right Information Panel

Create an optional collapsible panel that can display:

- Current conversation information.
- Detected intent.
- Detected language.
- Confidence score.
- Relevant knowledge base category.
- Support ticket information when applicable.

Keep this panel hidden by default to avoid clutter.

## 3. Chatbot Interaction Features

Connect the UI to the existing FastAPI backend.

Use the existing API endpoints and response schemas rather than inventing new ones.

Expected functionality:

- Send messages.
- Receive chatbot responses.
- Maintain session IDs.
- Load conversation history.
- Display loading states.
- Display API errors gracefully.
- Clear conversation.
- Submit helpful/not helpful feedback.
- Select suggested questions.

Do not hardcode chatbot answers in the frontend.

All chatbot responses must come from the backend.

## 4. Guided Support Ticket UI

When the chatbot detects a support request, display a structured guided workflow.

Make the workflow visually different from normal chat messages.

Include:

1. Issue category selection.
2. Problem description.
3. Affected module or form.
4. Summary of the issue.
5. Confirmation before submission.

Use interactive buttons, selectable cards, and clear progress indicators.

After successful creation, display a professional ticket confirmation card containing:
- Ticket reference.
- Issue category.
- Description.
- Current status.
- Creation timestamp.

Only show successful ticket confirmation after the backend confirms that the ticket was saved.

## 5. Feedback Components

After each chatbot response, provide:

- Helpful button.
- Not helpful button.
- Optional feedback comment.

Use subtle icons and avoid making the feedback controls visually dominant.

## 6. Language Support

The UI must support:

- English.
- Khmer.
- Mixed English and Khmer messages.

Provide a language selector in the interface.

Requirements:
- Khmer Unicode rendering.
- Font fallback suitable for Khmer.
- Correct text wrapping.
- No broken layouts for longer Khmer messages.
- Preserve the user's original message.
- Do not automatically translate user messages.

Suggested font stack:
- Inter for English.
- Noto Sans Khmer for Khmer.

## 7. Responsive Design

Desktop:
- Sidebar and main chat area.
- Optional information panel.

Tablet:
- Collapsible sidebar.
- Main chat area takes priority.

Mobile:
- Full-screen chat.
- Sidebar becomes a drawer.
- Input remains accessible at the bottom.
- Chat bubbles use available screen width appropriately.

## 8. Technical Requirements

Use:
- Nuxt 3.
- Vue 3 Composition API.
- TypeScript.
- Tailwind CSS.
- Nuxt UI 2 if it is already installed.

Use reusable components.

Suggested components:

```text
components/
├── chat/
│   ├── ChatSidebar.vue
│   ├── ChatHeader.vue
│   ├── ChatWelcome.vue
│   ├── ChatMessage.vue
│   ├── ChatMessageList.vue
│   ├── ChatInput.vue
│   ├── TypingIndicator.vue
│   ├── SuggestedQuestions.vue
│   ├── MessageFeedback.vue
│   ├── TicketConfirmation.vue
│   └── ChatInfoPanel.vue
```

Suggested composables:

```text
composables/
├── useChat.ts
├── useChatHistory.ts
└── useChatFeedback.ts
```

Keep API communication separate from UI components.

Use the existing API base URL configuration.

Avoid unnecessary dependencies.

Do not replace the existing backend or ML implementation.

## 9. Important UX Details

- Auto-scroll to the latest message.
- Preserve messages during loading.
- Prevent duplicate submissions.
- Show clear empty states.
- Show clear error states.
- Add hover and focus states.
- Ensure keyboard accessibility.
- Use consistent icons.
- Avoid excessive animations.
- Use skeleton loading where appropriate.
- Keep the interface clean and uncluttered.

## 10. Implementation Instructions

Before changing anything:

1. Inspect the existing frontend project.
2. Review the current Nuxt version and dependencies.
3. Inspect existing API integration and response schemas.
4. Identify reusable components.
5. Preserve working functionality.

Then implement the new design.

Do not rewrite the entire application unnecessarily.

Implement the UI in logical stages:
1. Design system and application layout.
2. Sidebar and welcome screen.
3. Chat messages and input.
4. Backend integration.
5. Guided support ticket workflow.
6. Feedback and conversation history.
7. Responsive design and polish.

After implementation:
- Run the frontend.
- Fix TypeScript errors.
- Fix console errors.
- Test API communication.
- Test English and Khmer rendering.
- Test mobile responsiveness.

## 11. Expected Result

Deliver a polished, modern enterprise chatbot interface that looks like a real internal SaaS product.

The final application should feel professional enough to demonstrate to managers or stakeholders.

Prioritize visual quality, usability, and functional integration over unnecessary features.

Do not leave nonfunctional buttons or fake interactions.

Preserve all existing backend functionality.