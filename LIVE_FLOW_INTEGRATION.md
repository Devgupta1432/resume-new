# Live Flow Integration - Real-Time Screening Visualization

## Overview

The Live Flow feature now automatically triggers and displays a real-time animated visualization of the resume screening workflow. When a user submits a screening request, they are automatically navigated to the Live Flow page where they can see the screening progress with an animated dot moving through 8 stages.

## Architecture

### 1. **LiveFlowContext** (`src/context/LiveFlowContext.jsx`)

A React Context that manages global screening state:

```javascript
// Key state management
- liveScreeningData: Current screening session info (sessionId, jobId, status, etc.)
- isLiveScreening: Boolean flag indicating active screening
- currentStage: Current processing stage (0-7)
- stageHistory: Array of completed stages with timestamps
```

**Available methods:**
- `startLiveScreening(sessionId, jobId)` - Initiates a new screening session
- `updateStage(stageIndex, stageData)` - Updates progress to a new stage
- `completeLiveScreening(resultData)` - Marks screening as completed
- `resetLiveScreening()` - Clears all screening data

### 2. **Updated App.jsx**

Wrapped the entire application with `LiveFlowProvider` to make context available throughout:

```jsx
<LiveFlowProvider>
  <Router>
    {/* Routes */}
  </Router>
</LiveFlowProvider>
```

### 3. **Updated ResumeScreening.jsx**

Modified to automatically start Live Flow on form submission:

```javascript
// When user submits screening:
1. Collect resume files and job description
2. Call screening API
3. Extract session_id from response
4. Call startLiveScreening(sessionId, jobId)
5. Auto-navigate to /live-flow page
```

### 4. **Updated LiveFlow.jsx**

Complete rewrite with real-time backend integration:

**Key Features:**
- Subscribes to LiveFlowContext for screening state
- Polls `/api/screening/status/{sessionId}` every 1 second
- Updates animated visualization based on actual backend progress
- Displays 8-stage workflow with animated moving dot
- Shows real-time progress percentage
- Includes stage history log
- Controls: Play, Pause, Reset, Speed adjustment (0.5x - 3x)

## Workflow Stages

The 8-stage workflow:

1. **Input** (📁) - Resume & Job Description uploaded
2. **Resume Parser** (👤) - Extracting candidate information
3. **Job Analyzer** (🎯) - Analyzing job requirements
4. **Skill Mapper** (🗂️) - Mapping skills and taxonomies
5. **Screening** (⚖️) - Initial match evaluation
6. **Evaluation** (📊) - Detailed analysis and scoring
7. **Recommendation** (🏆) - Making final decision
8. **Results** (✅) - Sending results to UI

## User Flow

### Starting a Screening

```
Resume Screening Page
    ↓
User uploads resume & job description
    ↓
Click "Start Screening"
    ↓
API call to backend
    ↓
Get session_id from response
    ↓
startLiveScreening(sessionId) in context
    ↓
Auto-navigate to /live-flow
    ↓
Live Flow page receives context data
    ↓
Polling starts, animation begins
    ↓
Real-time progress updates on screen
```

## Real-Time Data Flow

```
Backend Processing
    ↓
Live Flow polls /api/screening/status/{sessionId}
    ↓
Gets current_stage from API
    ↓
Updates displayedStage state
    ↓
SVG animation reflects new stage
    ↓
Stage history is logged
    ↓
When completed=true, animation stops
    ↓
Results displayed
```

## API Endpoints Required

The Live Flow expects these backend endpoints:

### 1. Screening Start
```
POST /api/screening/start
Request: { resume_file, job_description }
Response: { session_id, status, ... }
```

### 2. Screening Status (Polling)
```
GET /api/screening/status/{sessionId}
Response: {
  current_stage: 0-7,
  completed: boolean,
  results: { ... },
  memory_operations: [ ... ]
}
```

## UI Components

### Main Sections

1. **Header**
   - Title with Zap icon
   - Descriptive subtitle
   - Responsive design

2. **Alert Section**
   - Shows when no active screening
   - Direct link to Resume Screening page
   - Blue info box styling

3. **Control Panel**
   - Play/Pause/Reset buttons
   - Speed adjustment (0.5x - 3x)
   - Progress bar with percentage
   - Session info display

4. **SVG Visualization**
   - 8 colored stage circles
   - Animated dot with glow effect
   - Connection lines (solid for completed, dashed for pending)
   - Checkmarks on completed stages
   - Real-time stage descriptions

5. **Stage History**
   - Logs all completed stages
   - Shows timestamps
   - Completion status badges

## Animation Details

### Dot Movement
- Interpolates smoothly between stages
- Position calculated: `currentStage + currentDot`
- Speed adjustable via range slider

### Visual Indicators
- **Green dots**: Completed stages
- **Gray dots**: Pending stages
- **Animated dot**: Currently processing
- **Checkmarks**: Finished stages
- **Solid lines**: Completed paths
- **Dashed lines**: Pending paths
- **Glow effect**: Active stage processing
- **Progress bar**: Overall completion %

### Animation Loop
- Updates every 100ms
- Respects speed multiplier
- Smooth transitions between stages

## State Management Flow

```
User submits screening
    ↓
ResumeScreening calls startLiveScreening()
    ↓
LiveFlowContext state updated
    ↓
LiveFlow component receives context
    ↓
useEffect detects isLiveScreening = true
    ↓
Polling interval starts
    ↓
API calls update displayedStage
    ↓
SVG re-renders with new stage
    ↓
Animation continues until completed
    ↓
resetLiveScreening() clears state
```

## Error Handling

- Displays blue alert if no active screening
- Red error messages for API failures
- Graceful fallback if polling encounters issues
- Navigation option to return to screening page

## Performance Considerations

- Polling interval: 1 second (adjustable)
- Animation frame update: 100ms
- Stage history stored in memory
- Context prevents prop drilling
- SVG rendering optimized with memoization

## Future Enhancements

1. WebSocket integration for real-time updates (instead of polling)
2. Memory operation details display per stage
3. Agent activity logs during processing
4. Export screening report
5. Comparison between multiple screenings
6. Stage timing analytics
7. Skill matching details visualization
8. Recommendation reasoning display

## Testing the Integration

### Manual Test Flow

1. Navigate to Resume Screening page
2. Upload a resume file
3. Paste or upload job description
4. Click "Start Screening"
5. Should auto-navigate to Live Flow
6. Watch animation progress through stages
7. Try Play/Pause/Reset controls
8. Adjust animation speed
9. Wait for completion

### Expected Behavior

- Animation should start automatically
- Progress updates every ~1-2 seconds
- Dot moves smoothly between stages
- Stage history accumulates
- Progress bar fills gradually
- Completion detected when API returns completed=true
- Results displayed after animation ends

## Browser Compatibility

- Chrome/Edge 90+
- Firefox 88+
- Safari 14+
- Mobile browsers (responsive design)

## Styling

- Tailwind CSS for styling
- Responsive grid layouts
- Gradient backgrounds
- Lucide React icons
- SVG-based animation
- Smooth transitions and hover effects

## Configuration

**Adjustable settings in code:**

```javascript
// Polling interval (ms)
const interval = setInterval(() => { ... }, 1000)

// Animation frame interval (ms)
setInterval(() => { ... }, 100)

// Speed range (slider)
min="0.5" max="3" step="0.5"
```

---

## Summary

The Live Flow integration provides users with a complete, real-time view of their screening process. By combining React Context for state management, automatic navigation, SVG animations, and backend polling, users now get immediate visual feedback as their resumes are processed through the multi-stage screening workflow.
