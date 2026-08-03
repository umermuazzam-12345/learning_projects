import { useState } from "react";
import { ThemeProvider } from "./context/ThemeContext";
import { BasicPropsDemo } from "./components/01_BasicProps";
import { EventHandlingDemo } from "./components/02_EventHandling";
import { HooksWithTSDemo } from "./components/03_HooksWithTS";
import { GenericsDemo } from "./components/04_Generics";
import { ContextConsumerDemo } from "./components/05_ContextConsumer";
import { CustomHooksDemo } from "./components/06_CustomHooksDemo";
import { AdvancedPatternsDemo } from "./components/07_AdvancedPatterns";
import { UtilityTypesDemo } from "./components/08_UtilityTypes";
import "./App.css";

// ============================================================
// 📘 APP COMPONENT — TABLE OF CONTENTS
// ============================================================
// This is the root component. It demonstrates:
// 1. Typing the useState hook with a union type for the active lesson
// 2. Using "as const" for the lessons array
// 3. Array.map with typed items
// ============================================================

// 🔑 "as const" makes this array READONLY with LITERAL types.
// Each lesson's id becomes a specific string literal, not just "string".
const lessons = [
  { id: "props", title: "1. Basic Props Typing" },
  { id: "events", title: "2. Event Handling" },
  { id: "hooks", title: "3. Hooks with TypeScript" },
  { id: "generics", title: "4. Generics in React" },
  { id: "context", title: "5. Context API" },
  { id: "custom-hooks", title: "6. Custom Hooks" },
  { id: "advanced", title: "7. Advanced Patterns" },
  { id: "utility", title: "8. Utility Types" },
] as const;

// 🔑 Extract the lesson id type from the array using indexed access types
type LessonId = (typeof lessons)[number]["id"];
// Result: "props" | "events" | "hooks" | "generics" | "context" | "custom-hooks" | "advanced" | "utility"

function App() {
  // 🔑 useState with a union type — activeLesson can be null or one of the lesson IDs
  const [activeLesson, setActiveLesson] = useState<LessonId | "all">("all");

  // 🔑 A Map (Record) from lesson ID to its component — fully type-safe
  const lessonComponents: Record<LessonId, React.ReactNode> = {
    props: <BasicPropsDemo />,
    events: <EventHandlingDemo />,
    hooks: <HooksWithTSDemo />,
    generics: <GenericsDemo />,
    context: <ContextConsumerDemo />,
    "custom-hooks": <CustomHooksDemo />,
    advanced: <AdvancedPatternsDemo />,
    utility: <UtilityTypesDemo />,
  };

  return (
    <ThemeProvider>
      <div className="app">
        <header className="app-header">
          <h1>React + TypeScript Learning Guide</h1>
          <p>
            Interactive examples of every TypeScript concept used in React.
            <br />
            <strong>
              Open these files in your IDE to see the comments and hover for
              type information!
            </strong>
          </p>
        </header>

        <nav className="lesson-nav">
          <button
            className={`nav-btn ${activeLesson === "all" ? "active" : ""}`}
            onClick={() => setActiveLesson("all")}
          >
            Show All
          </button>
          {lessons.map((lesson) => (
            <button
              key={lesson.id}
              className={`nav-btn ${activeLesson === lesson.id ? "active" : ""}`}
              onClick={() => setActiveLesson(lesson.id)}
            >
              {lesson.title}
            </button>
          ))}
        </nav>

        <main className="lesson-content">
          {activeLesson === "all" ? (
            // Show all lessons
            Object.values(lessonComponents).map((component, index) => (
              <div key={index} className="lesson-section">
                {component}
              </div>
            ))
          ) : (
            // Show selected lesson
            <div className="lesson-section">
              {lessonComponents[activeLesson]}
            </div>
          )}
        </main>

        <footer className="app-footer">
          <p>
            Check the <code>src/types/index.ts</code> file for all type
            definitions, and each component file for detailed comments.
          </p>
        </footer>
      </div>
    </ThemeProvider>
  );
}

export default App;
