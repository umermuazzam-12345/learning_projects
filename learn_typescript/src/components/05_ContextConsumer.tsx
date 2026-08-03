import { useTheme } from "../context/ThemeContext";

// ============================================================
// 📘 LESSON 5 (continued): CONSUMING CONTEXT WITH TYPESCRIPT
// ============================================================
// This component uses our typed ThemeContext.
// Thanks to our useTheme() custom hook, we get full type safety.
// ============================================================

export function ContextConsumerDemo() {
  // 🔑 useTheme() returns ThemeContextType — fully typed!
  // Destructuring gives us typed properties with autocomplete.
  const { theme, toggleTheme, colors } = useTheme();

  return (
    <section>
      <h2>Lesson 5: Context API with TypeScript</h2>
      <p className="lesson-desc">
        The Context API + TypeScript pattern: create a typed context, a provider,
        and a custom hook. Consumers get full type safety and autocomplete.
      </p>

      <div
        className="example-box"
        style={{
          backgroundColor: colors.background,
          color: colors.text,
          border: `1px solid ${colors.border}`,
          transition: "all 0.3s ease",
        }}
      >
        <h4>Theme Context Demo</h4>
        <p>
          Current theme: <strong>{theme}</strong>
        </p>
        <p>
          Background: <code>{colors.background}</code> | Text:{" "}
          <code>{colors.text}</code>
        </p>
        <p>
          Primary: <code style={{ color: colors.primary }}>{colors.primary}</code>{" "}
          | Secondary:{" "}
          <code style={{ color: colors.secondary }}>{colors.secondary}</code>
        </p>

        <button
          className="demo-btn"
          onClick={toggleTheme}
          style={{
            backgroundColor: colors.primary,
            color: theme === "dark" ? "#1f2937" : "#ffffff",
          }}
        >
          Toggle to {theme === "light" ? "Dark" : "Light"} Theme
        </button>

        {/* 🔑 NOTICE: Everything is type-safe!
            - theme is "light" | "dark" (not just string)
            - toggleTheme is () => void (not any)
            - colors.background is string (TypeScript knows all color properties)
            If we typo'd "colors.backgrond", TypeScript would catch it! */}
      </div>
    </section>
  );
}
