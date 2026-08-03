import { useState } from "react";

// ============================================================
// 📘 LESSON 7: ADVANCED TYPESCRIPT PATTERNS IN REACT
// ============================================================
// These patterns are used in production-grade React+TS codebases.
// They build on everything you've learned so far.
// ============================================================

// ============================================================
// PATTERN 1: DISCRIMINATED UNIONS FOR COMPONENT VARIANTS
// ============================================================
// Sometimes a component has COMPLETELY DIFFERENT props based on a "mode".
// Discriminated unions make this type-safe.

// A notification can be either a simple message OR an action notification.
// Each has different required props.
type NotificationProps =
  | {
      type: "simple";
      message: string;
      // 🔑 When type is "simple", only message is available
    }
  | {
      type: "action";
      message: string;
      actionLabel: string;
      onAction: () => void;
      // 🔑 When type is "action", actionLabel and onAction are ALSO required
    }
  | {
      type: "progress";
      message: string;
      progress: number; // 0-100
      // 🔑 When type is "progress", progress is required
    };

function Notification(props: NotificationProps) {
  // 🔑 DISCRIMINATED UNION: switch on "type" and TypeScript narrows the rest
  const baseStyle = {
    padding: "12px",
    borderRadius: "6px",
    marginBottom: "8px",
    backgroundColor: "#f0f9ff",
    border: "1px solid #bae6fd",
  };

  switch (props.type) {
    case "simple":
      return <div style={baseStyle}>{props.message}</div>;

    case "action":
      return (
        <div style={{ ...baseStyle, display: "flex", justifyContent: "space-between" }}>
          <span>{props.message}</span>
          <button className="demo-btn" onClick={props.onAction}>
            {props.actionLabel}
            {/* 🔑 props.actionLabel is available ONLY because type is "action" */}
          </button>
        </div>
      );

    case "progress":
      return (
        <div style={baseStyle}>
          <p>{props.message}</p>
          <div style={{ backgroundColor: "#e5e7eb", borderRadius: "4px", height: "8px" }}>
            <div
              style={{
                width: `${props.progress}%`,
                backgroundColor: "#3b82f6",
                height: "100%",
                borderRadius: "4px",
                transition: "width 0.3s",
              }}
            />
          </div>
          <small>{props.progress}% complete</small>
        </div>
      );
  }
}

// ============================================================
// PATTERN 2: POLYMORPHIC COMPONENT ("as" PROP)
// ============================================================
// This pattern lets a component render as ANY HTML element.
// Material UI, Chakra UI, etc. all use this pattern.

// 🔑 React.ElementType represents any valid JSX element:
// "div", "span", "a", "button", or any React component

type TextProps<C extends React.ElementType> = {
  as?: C; // The element to render as
  children: React.ReactNode;
  bold?: boolean;
  color?: string;
} & Omit<React.ComponentPropsWithoutRef<C>, "as" | "children" | "color">;
// 🔑 Omit removes props we define ourselves to avoid conflicts.
// React.ComponentPropsWithoutRef<C> gives us ALL native props for element C.
// So if as="a", we automatically get href, target, etc.!

function Text<C extends React.ElementType = "span">({
  as,
  children,
  bold = false,
  color,
  ...rest
}: TextProps<C>) {
  // 🔑 Default element is "span" (from the generic default = "span")
  const Component = as || "span";

  return (
    <Component
      style={{
        fontWeight: bold ? "bold" : "normal",
        color: color || "inherit",
      }}
      {...rest}
    >
      {children}
    </Component>
  );
}

// ============================================================
// PATTERN 3: TYPE NARROWING & TYPE GUARDS
// ============================================================
// Type guards are functions that help TypeScript narrow types.

interface Dog {
  kind: "dog";
  breed: string;
  bark: () => string;
}

interface Cat {
  kind: "cat";
  color: string;
  purr: () => string;
}

interface Fish {
  kind: "fish";
  waterType: "fresh" | "salt";
  swim: () => string;
}

type Animal = Dog | Cat | Fish;

// 🔑 TYPE GUARD FUNCTION
// The return type "animal is Dog" is a TYPE PREDICATE.
// It tells TypeScript: "if this returns true, the parameter is a Dog"
function isDog(animal: Animal): animal is Dog {
  return animal.kind === "dog";
}

function isCat(animal: Animal): animal is Cat {
  return animal.kind === "cat";
}

function AnimalCard({ animal }: { animal: Animal }) {
  // 🔑 Using type guards to safely access specific properties
  if (isDog(animal)) {
    // TypeScript KNOWS animal is Dog here!
    return (
      <div className="animal-card">
        🐕 Dog — Breed: {animal.breed} — Says: {animal.bark()}
      </div>
    );
  }

  if (isCat(animal)) {
    // TypeScript KNOWS animal is Cat here!
    return (
      <div className="animal-card">
        🐱 Cat — Color: {animal.color} — Says: {animal.purr()}
      </div>
    );
  }

  // TypeScript KNOWS animal is Fish here (by elimination)!
  return (
    <div className="animal-card">
      🐟 Fish — Water: {animal.waterType} — {animal.swim()}
    </div>
  );
}

// ============================================================
// PATTERN 4: CONDITIONAL PROPS (if X then Y is required)
// ============================================================
// Sometimes prop B is only required when prop A has a certain value.

type InputFieldProps =
  | {
      type: "text" | "email" | "password";
      value: string;
      onChange: (value: string) => void;
      // 🔑 For text inputs, value is string
    }
  | {
      type: "number";
      value: number;
      onChange: (value: number) => void;
      min?: number;
      max?: number;
      // 🔑 For number inputs, value is number AND min/max become available
    }
  | {
      type: "checkbox";
      checked: boolean;
      onChange: (checked: boolean) => void;
      // 🔑 For checkboxes, it's "checked" not "value"!
    };

function TypedInput(props: InputFieldProps) {
  switch (props.type) {
    case "text":
    case "email":
    case "password":
      return (
        <input
          type={props.type}
          value={props.value}
          onChange={(e) => props.onChange(e.target.value)}
          className="demo-input"
        />
      );

    case "number":
      return (
        <input
          type="number"
          value={props.value}
          min={props.min}
          max={props.max}
          onChange={(e) => props.onChange(Number(e.target.value))}
          className="demo-input"
        />
      );

    case "checkbox":
      return (
        <input
          type="checkbox"
          checked={props.checked}
          onChange={(e) => props.onChange(e.target.checked)}
        />
      );
  }
}

// ============================================================
// PATTERN 5: TYPEOF AND KEYOF IN PRACTICE
// ============================================================

// A configuration object
const APP_CONFIG = {
  apiUrl: "https://api.example.com",
  maxRetries: 3,
  features: {
    darkMode: true,
    notifications: true,
    analytics: false,
  },
} as const;

// 🔑 "typeof" extracts the TYPE from a VALUE
// type AppConfig = typeof APP_CONFIG;
// Result: { readonly apiUrl: "https://api.example.com"; readonly maxRetries: 3; ... }

// 🔑 "keyof" gets all KEYS of a type as a union
// type ConfigKey = keyof AppConfig;
// Result: "apiUrl" | "maxRetries" | "features"

// 🔑 Combining typeof + keyof to get feature flag names
type FeatureFlag = keyof typeof APP_CONFIG.features;
// Result: "darkMode" | "notifications" | "analytics"

function FeatureToggle({
  feature,
  enabled,
}: {
  feature: FeatureFlag; // Only valid feature names allowed!
  enabled: boolean;
}) {
  return (
    <div
      style={{
        display: "flex",
        justifyContent: "space-between",
        padding: "4px 0",
      }}
    >
      <span>{feature}</span>
      <span
        style={{
          color: enabled ? "#22c55e" : "#ef4444",
          fontWeight: "bold",
        }}
      >
        {enabled ? "ON" : "OFF"}
      </span>
    </div>
  );
}

// ============================================================
// DEMO COMPONENT
// ============================================================
export function AdvancedPatternsDemo() {
  const [textValue, setTextValue] = useState<string>("hello");
  const [numValue, setNumValue] = useState<number>(42);
  const [checkValue, setCheckValue] = useState<boolean>(false);
  const [progress, setProgress] = useState<number>(45);

  const animals: Animal[] = [
    { kind: "dog", breed: "Labrador", bark: () => "Woof woof!" },
    { kind: "cat", color: "Orange", purr: () => "Purrrr..." },
    { kind: "fish", waterType: "fresh", swim: () => "Splash splash!" },
  ];

  return (
    <section>
      <h2>Lesson 7: Advanced TypeScript Patterns</h2>
      <p className="lesson-desc">
        These patterns are used in production React+TS codebases: discriminated
        unions for variants, polymorphic components, type guards, conditional
        props, and typeof/keyof.
      </p>

      {/* --- Discriminated Unions --- */}
      <div className="example-box">
        <h4>Pattern 1: Discriminated Unions — Component Variants</h4>
        <p className="code-hint">
          Each notification type has different required props. TypeScript enforces
          this at compile time!
        </p>
        <Notification type="simple" message="This is a simple notification." />
        <Notification
          type="action"
          message="New update available!"
          actionLabel="Update Now"
          onAction={() => alert("Updating...")}
          // 🔑 Remove actionLabel and TypeScript will show an error!
        />
        <Notification
          type="progress"
          message="Downloading files..."
          progress={progress}
        />
        <input
          type="range"
          min={0}
          max={100}
          value={progress}
          onChange={(e) => setProgress(Number(e.target.value))}
          style={{ width: "100%" }}
        />
      </div>

      {/* --- Polymorphic Component --- */}
      <div className="example-box">
        <h4>Pattern 2: Polymorphic Component — "as" prop</h4>
        <p className="code-hint">
          Same component renders as different HTML elements with their native
          props!
        </p>
        <div style={{ display: "flex", flexDirection: "column", gap: "8px" }}>
          {/* Renders as <span> (default) */}
          <Text bold color="#4f46e5">
            I'm a bold span (default)
          </Text>

          {/* Renders as <p> */}
          <Text as="p" color="#059669">
            I'm a paragraph element
          </Text>

          {/* Renders as <h3> */}
          <Text as="h3" bold>
            I'm an h3 element
          </Text>

          {/* 🔑 Renders as <a> — and TypeScript gives us href, target, etc.! */}
          <Text as="a" href="https://typescriptlang.org" target="_blank" color="#2563eb">
            I'm an anchor tag with href (try hovering the props!)
          </Text>
        </div>
      </div>

      {/* --- Type Guards --- */}
      <div className="example-box">
        <h4>Pattern 3: Type Guards — Type-safe type narrowing</h4>
        <p className="code-hint">
          Type guard functions use "is" keyword to tell TypeScript what type a
          value is after the check.
        </p>
        {animals.map((animal, index) => (
          <AnimalCard key={index} animal={animal} />
        ))}
      </div>

      {/* --- Conditional Props --- */}
      <div className="example-box">
        <h4>Pattern 4: Conditional Props — Different props per variant</h4>
        <p className="code-hint">
          Text input needs "value: string", number input needs "value: number",
          checkbox needs "checked: boolean". All type-safe!
        </p>
        <div style={{ display: "flex", flexDirection: "column", gap: "8px" }}>
          <div>
            <label>Text input (value: string): </label>
            <TypedInput type="text" value={textValue} onChange={setTextValue} />
            <span> → {textValue}</span>
          </div>
          <div>
            <label>Number input (value: number): </label>
            <TypedInput
              type="number"
              value={numValue}
              onChange={setNumValue}
              min={0}
              max={100}
              // 🔑 min and max are ONLY available when type is "number"!
            />
            <span> → {numValue}</span>
          </div>
          <div>
            <label>Checkbox (checked: boolean): </label>
            <TypedInput type="checkbox" checked={checkValue} onChange={setCheckValue} />
            <span> → {checkValue ? "checked" : "unchecked"}</span>
          </div>
        </div>
      </div>

      {/* --- typeof + keyof --- */}
      <div className="example-box">
        <h4>Pattern 5: typeof & keyof — Extract types from values</h4>
        <p className="code-hint">
          <code>keyof typeof APP_CONFIG.features</code> = "darkMode" |
          "notifications" | "analytics"
        </p>
        {(Object.keys(APP_CONFIG.features) as FeatureFlag[]).map((feature) => (
          <FeatureToggle
            key={feature}
            feature={feature}
            enabled={APP_CONFIG.features[feature]}
          />
        ))}
      </div>
    </section>
  );
}
