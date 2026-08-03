import { createContext, useContext, useState } from "react";
import type { ThemeContextType } from "../types";

// ============================================================
// 📘 LESSON 5: CONTEXT API WITH TYPESCRIPT
// ============================================================
// Context API in TypeScript requires you to type the context value.
// This ensures every consumer gets proper autocomplete and type checking.
//
// The pattern is:
// 1. Define the context type (we did this in types/index.ts)
// 2. Create the context with createContext<Type>
// 3. Create a Provider component
// 4. Create a custom hook for consuming the context
// ============================================================

// ============================================================
// STEP 1: Create the context
// ============================================================
// createContext needs a default value OR null.
// We use "null" and handle it in our custom hook.
// The generic <ThemeContextType | null> tells TypeScript the possible values.

const ThemeContext = createContext<ThemeContextType | null>(null);
// 🔑 Why null? Because if a component tries to use the context OUTSIDE
// the Provider, we want to detect that and throw a helpful error.
// This is better than providing a fake default value.

// ============================================================
// STEP 2: Define the theme values
// ============================================================
const themes = {
  light: {
    background: "#ffffff",
    text: "#1f2937",
    primary: "#4f46e5",
    secondary: "#6b7280",
    border: "#e5e7eb",
  },
  dark: {
    background: "#1f2937",
    text: "#f9fafb",
    primary: "#818cf8",
    secondary: "#9ca3af",
    border: "#374151",
  },
} as const;
// 🔑 "as const" makes this a READONLY object with LITERAL types.
// Without it, TypeScript would widen "light" colors to just "string".
// With "as const", each value is a specific string literal like "#ffffff".

// ============================================================
// STEP 3: Create the Provider component
// ============================================================
// React.PropsWithChildren gives us the "children" prop typed correctly.

export function ThemeProvider({ children }: React.PropsWithChildren) {
  const [theme, setTheme] = useState<"light" | "dark">("light");
  // 🔑 useState<"light" | "dark"> restricts the state to only these values.
  // setTheme("blue") would be a TypeScript ERROR!

  const toggleTheme = () => {
    setTheme((prev) => (prev === "light" ? "dark" : "light"));
  };

  // 🔑 The value object must match ThemeContextType EXACTLY.
  // If you forget a property, TypeScript will show an error.
  const value: ThemeContextType = {
    theme,
    toggleTheme,
    colors: themes[theme],
  };

  return (
    <ThemeContext.Provider value={value}>{children}</ThemeContext.Provider>
  );
}

// ============================================================
// STEP 4: Create a custom hook for consuming the context
// ============================================================
// This is the RECOMMENDED pattern for Context + TypeScript.
// It handles the null check and provides proper types to consumers.

export function useTheme(): ThemeContextType {
  const context = useContext(ThemeContext);

  // 🔑 TYPE GUARD: if context is null, the component is outside the Provider.
  // After this check, TypeScript KNOWS context is ThemeContextType (not null).
  if (context === null) {
    throw new Error("useTheme must be used within a ThemeProvider");
  }

  return context;
  // 🔑 Return type is ThemeContextType (not ThemeContextType | null)
  // because we threw an error if it was null.
  // Consumers get full type safety without null checks!
}
