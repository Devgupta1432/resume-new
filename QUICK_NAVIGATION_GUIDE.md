# Quick Navigation Guide - New UI Pages

## 🗺️ Map of New Pages

```
Resume Screening Platform
│
├─ Dashboard (/)
├─ Resume Screening (/screening)
├─ Candidates (/candidates)
├─ AI Agents (/agents)
├─ Memory Management (/memory)
│
├─ 🆕 Architecture (/architecture)      ← System design overview
├─ 🆕 Workflow Diagram (/workflow)      ← Agent coordination & memory flow
├─ 🆕 Documentation (/documentation)    ← Complete system guide
│
└─ Settings (/settings)
```

---

## 📚 When to Use Each Page

### **Architecture Page** (`/architecture`)
- **Best for:** High-level system overview
- **Contains:**
  - System architecture diagram
  - Layer breakdown (UI, API, Agents, Memory, Database)
  - Data flow overview
  - Component information cards
- **User:** New team members, stakeholders, executives
- **Time:** 5-10 minutes to understand

---

### **Workflow Diagram Page** (`/workflow`)
- **Best for:** Understanding how agents work together
- **Contains:**
  - Interactive agent-memory workflow diagram
  - Expandable agent cards (input/output/memory access)
  - Memory types overview
  - 8-step data flow breakdown
  - Agent-memory interaction matrix
- **User:** Developers, technical team, those debugging workflow
- **Time:** 10-15 minutes for detailed understanding

---

### **Documentation Page** (`/documentation`)
- **Best for:** Deep dive into how everything works
- **Contains:**
  - System overview
  - 5 Memory types explained in detail
  - 6 Agents with roles and responsibilities
  - Complete screening workflow (8 steps)
  - Agent-memory communication protocol
  - API endpoints reference
  - Troubleshooting guide (why memory shows zero)
  - Performance optimization info
- **User:** Developers, support team, anyone needing details
- **Time:** 20-30 minutes for complete read

---

## 🎓 Learning Paths

### Path 1: "Quick Overview" (15 minutes)
1. Read Architecture page (5 min)
2. Glance at Workflow Diagram (10 min)
3. Skip Documentation for now

### Path 2: "Complete Understanding" (45 minutes)
1. Read Architecture page (5 min)
2. Study Workflow Diagram thoroughly (15 min)
   - Expand each agent card
   - Review the data flow table
   - Check the interaction matrix
3. Read Documentation page sections:
   - Memory Management System (10 min)
   - Agents & Roles (10 min)
   - Complete Screening Workflow (5 min)

### Path 3: "Troubleshooting Focus" (20 minutes)
1. Go to Documentation page
2. Jump to "Memory Management System" section
3. Read "Why Memory Shows Zero" section
4. Check "Screening Two Resumes for Same Job ID" section
5. Reference Quick Reference section

### Path 4: "Developer Deep Dive" (60 minutes)
1. Architecture page (5 min)
2. Workflow Diagram - all sections (20 min)
3. Documentation page - all sections (25 min)
4. API Endpoints section (5 min)
5. Review Troubleshooting (5 min)

---

## 🔍 Finding Specific Information

| Need to Know | Go To | Section |
|---|---|---|
| How many agents? | Workflow or Documentation | Agents details |
| What are memory types? | Documentation | Memory Management System |
| Why is screening slow? | Documentation | Complete Workflow - Performance Tips |
| How do agents talk to each other? | Workflow + Documentation | Agent-Memory Communication |
| What's the job analyzer do? | Workflow or Documentation | Agent Details |
| Why do I see zero memory? | Documentation | "Why Memory Shows Zero" |
| What data is in Semantic memory? | Documentation or Workflow | Memory Types section |
| Agent input/output? | Workflow | Agent Cards (expand) |
| API endpoints? | Documentation | API Endpoints section |
| Memory matrix? | Workflow | Agent-Memory Interaction Matrix |

---

## 💡 Tips for Each Page

### Architecture Page Tips:
- Look at the layer colors to understand the structure
- Read the "Data Flow Overview" section for step-by-step process
- Reference the info cards on the right side
- Understand: Flow goes DOWN (input → agents → memory → storage)

### Workflow Diagram Tips:
- Start with the main SVG diagram at top
- Expand agent cards (blue buttons with agent names)
- Use the data flow table to understand sequence
- Check the interaction matrix to see which agent uses which memory
- Color coding: Purple=agents, Green=memory, Blue=input, etc.

### Documentation Tips:
- Use the expandable sections (click to expand)
- Each section is standalone - read in any order
- Look for colored boxes with key information
- Scroll to Quick Reference at bottom for summaries
- Use Ctrl+F to search for specific terms

---

## 🎯 Recommended Reading Order

### First Time (Complete Overview):
1. ✅ Start: Architecture page (understand the big picture)
2. ✅ Next: Workflow Diagram (see how data flows)
3. ✅ Deep dive: Documentation (learn the details)

### Subsequent Visits (For Specific Info):
- Use the table above to find which page has what
- Use Ctrl+F within each page to search
- Use sidebar to jump between pages quickly

---

## 📱 Mobile/Responsive Design

All three pages are fully responsive:
- ✅ Desktop: Full side-by-side layout
- ✅ Tablet: Stacked layout with good spacing
- ✅ Mobile: Single column, optimized for scrolling
- ✅ Diagrams scale automatically
- ✅ Tables scroll horizontally on mobile

---

## 🔗 Cross-References

### From Architecture Page:
- "Learn more" → Go to Workflow Diagram for details
- "Agent roles" → Go to Documentation for complete agent guide

### From Workflow Diagram:
- "What does this agent do?" → Click to expand, or go to Documentation
- "What's in this memory?" → Check Memory Types Overview section
- "How much time does this take?" → Go to Documentation for performance info

### From Documentation:
- "Show me the flow" → Go to Workflow Diagram
- "Visual overview" → Go to Architecture page
- "Agent input/output" → Go to Workflow Diagram for card view

---

## ✨ Feature Highlights

### Interactive Elements:
- **Expandable Sections** - Click headers to show/hide content
- **Expandable Cards** - Agent cards and memory cards expand on click
- **Hover Effects** - Cards highlight on hover
- **Color Coding** - Different colors for different concepts
- **Responsive Tables** - Tables resize for different screens

### Visual Elements:
- **SVG Diagrams** - Scalable vector graphics
- **Icons** - Lucide React icons for visual context
- **Color Gradients** - Professional styling
- **Clear Typography** - Easy to read text hierarchy

### Content Organization:
- **Sections** - Organized by topic
- **Quick Reference** - Quick lookup sections
- **Examples** - Real-world examples throughout
- **Matrix/Tables** - Structured data display

---

## 🎓 For Different Roles

### For Project Managers:
- Read: Architecture page (5 min)
- Reference: Overview section of Documentation

### For Business Analysts:
- Read: Architecture page + Workflow Diagram (15 min)
- Deep dive: Complete Screening Workflow section

### For Developers:
- Read: All three pages thoroughly (60 min)
- Keep handy: Workflow Diagram and API Endpoints

### For QA Engineers:
- Read: Complete Screening Workflow (15 min)
- Reference: Workflow Diagram for expected behavior
- Check: Activity logging and memory sections

### For Support/Success:
- Read: Documentation page (30 min)
- Keep handy: "Why Memory Shows Zero" and troubleshooting sections

### For New Team Members:
- Day 1: Read Architecture page (5 min)
- Day 2-3: Study Workflow Diagram (20 min)
- Day 4-5: Deep dive Documentation (45 min)
- Ongoing: Reference pages as needed

---

## 🚀 Getting Started

### To Access the New Pages:
1. Start the development server: `npm run dev`
2. Open browser to `http://localhost:5173` (or your configured port)
3. Click on "Architecture", "Workflow Diagram", or "Documentation" in the sidebar

### To Navigate:
- Use sidebar links to jump between pages
- Use back/forward buttons or sidebar to navigate
- Use Ctrl+F within a page to search
- Sections are collapsible for easier reading

### Mobile/Tablet:
- Sidebar may collapse on smaller screens
- Tap the menu icon to see navigation
- All content is responsive and mobile-friendly

---

## 📞 Quick Help

**Can't find something?**
1. Check the table: "Finding Specific Information"
2. Use Ctrl+F to search within a page
3. Try a different page (concept might be explained there)
4. Check the Quick Reference sections

**Page not loading?**
1. Refresh the page (Ctrl+R)
2. Clear browser cache
3. Check browser console for errors
4. Verify build succeeded: `npm run build`

**Want to edit content?**
1. Documentation.jsx (25KB) - Text content
2. WorkflowDiagram.jsx (24KB) - Diagram and cards
3. Architecture.jsx (16KB) - Architecture content (existing)

---

**Happy exploring! These pages are designed to help you understand and work with the Resume Screening Platform effectively.** 🎯
