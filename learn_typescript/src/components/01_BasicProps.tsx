import type { User, UserRole, ButtonVariant, ButtonSize } from "../types";
// 🔑 "import type" is required when "verbatimModuleSyntax" is enabled.
// It tells TypeScript: "these imports are ONLY used for types, not runtime values."
// This helps bundlers tree-shake better and makes intent clear.

// ============================================================
// 📘 LESSON 1: BASIC PROPS TYPING
// ============================================================
// In React JS (without TypeScript), you'd use PropTypes or no validation at all.
// With TypeScript, you define the EXACT shape of props using an interface or type.
// This gives you autocomplete, compile-time errors, and self-documenting code.
// ============================================================

// ----- PATTERN 1: Inline Props (quick & simple) -----
// For very simple components, you can type props inline.
// This is fine for tiny components but doesn't scale well.

export function Greeting({ name, age }: { name: string; age: number }) {
  return (
    <div className="example-box">
      <h4>Pattern 1: Inline Props</h4>
      <p>
        Hello, {name}! You are {age} years old.
      </p>
    </div>
  );
}

// ----- PATTERN 2: Interface Props (recommended for most cases) -----
// Define an interface ABOVE the component, then use it.
// This is the most common pattern you'll see in production React+TS code.

interface UserCardProps {
  user: User; // Using our imported User type
  showEmail?: boolean; // "?" means optional, defaults to undefined
  onSelect: (userId: number) => void; // Function prop: takes userId, returns nothing
}

export function UserCard({ user, showEmail = true, onSelect }: UserCardProps) {
  // 🔑 NOTICE: "showEmail = true" is a default value.
  // TypeScript knows showEmail is boolean (not boolean | undefined) after the default.

  return (
    <div className="example-box card" onClick={() => onSelect(user.id)}>
      <h4>Pattern 2: Interface Props</h4>
      <p>
        <strong>{user.name}</strong> ({user.role})
      </p>
      {/* TypeScript knows user.email is string because User interface says so */}
      {showEmail && <p>Email: {user.email}</p>}
      {/* user.avatar is optional (string | undefined), so we check before using */}
      {user.avatar && <img src={user.avatar} alt={user.name} />}
    </div>
  );
}

// ----- PATTERN 3: Props with Children -----
// React.PropsWithChildren automatically adds "children?: React.ReactNode"
// React.ReactNode = string | number | JSX | null | undefined | array of these

interface PanelProps {
  title: string;
  bordered?: boolean;
}

// Method A: Using React.PropsWithChildren wrapper
export function Panel({
  title,
  bordered = false,
  children,
}: React.PropsWithChildren<PanelProps>) {
  return (
    <div
      className="example-box"
      style={{ border: bordered ? "2px solid #4f46e5" : "1px solid #e5e7eb" }}
    >
      <h4>Pattern 3: Props with Children</h4>
      <h3>{title}</h3>
      {children}
    </div>
  );
}

// Method B: Explicitly typing children (more control)
interface AlertProps {
  severity: "info" | "warning" | "error" | "success"; // String literal union
  children: React.ReactNode; // Explicitly required children
  onClose?: () => void;
}

export function Alert({ severity, children, onClose }: AlertProps) {
  const colors: Record<AlertProps["severity"], string> = {
    // 🔑 Record<Keys, Value> creates a type where every key maps to a value type.
    // AlertProps["severity"] extracts the union type from the severity prop.
    // This ensures we handle ALL severity values — if we add a new one, TS will error!
    info: "#3b82f6",
    warning: "#f59e0b",
    error: "#ef4444",
    success: "#22c55e",
  };

  return (
    <div
      className="example-box"
      style={{
        borderLeft: `4px solid ${colors[severity]}`,
        padding: "12px",
        display: "flex",
        justifyContent: "space-between",
      }}
    >
      <div>
        <strong>[{severity.toUpperCase()}]</strong> {children}
      </div>
      {onClose && (
        <button onClick={onClose} style={{ cursor: "pointer" }}>
          ✕
        </button>
      )}
    </div>
  );
}

// ----- PATTERN 4: Props with Union Types -----
// Sometimes a component behaves differently based on a "variant".
// Union types make this type-safe.

interface ButtonProps {
  label: string;
  variant?: ButtonVariant; // "primary" | "secondary" | "danger" | "ghost"
  size?: ButtonSize; // "small" | "medium" | "large"
  disabled?: boolean;
  onClick: () => void;
}

export function Button({
  label,
  variant = "primary",
  size = "medium",
  disabled = false,
  onClick,
}: ButtonProps) {
  // TypeScript knows "variant" is exactly one of the ButtonVariant values.
  // If you try variant === "nonexistent", TypeScript will catch the error!

  const sizeMap: Record<ButtonSize, string> = {
    small: "0.5rem 1rem",
    medium: "0.75rem 1.5rem",
    large: "1rem 2rem",
  };

  const variantColors: Record<ButtonVariant, { bg: string; color: string }> = {
    primary: { bg: "#4f46e5", color: "white" },
    secondary: { bg: "#e5e7eb", color: "#1f2937" },
    danger: { bg: "#ef4444", color: "white" },
    ghost: { bg: "transparent", color: "#4f46e5" },
  };

  return (
    <button
      onClick={onClick}
      disabled={disabled}
      style={{
        padding: sizeMap[size],
        backgroundColor: variantColors[variant].bg,
        color: variantColors[variant].color,
        border: variant === "ghost" ? "1px solid #4f46e5" : "none",
        borderRadius: "6px",
        cursor: disabled ? "not-allowed" : "pointer",
        opacity: disabled ? 0.5 : 1,
        marginRight: "8px",
      }}
    >
      {label}
    </button>
  );
}

// ----- PATTERN 5: Destructuring with Renaming -----
// Sometimes you want to rename a prop during destructuring.
// TypeScript still validates the ORIGINAL name from the interface.

interface BadgeProps {
  text: string;
  role: UserRole;
}

export function Badge({ text, role: userRole }: BadgeProps) {
  // 🔑 "role: userRole" means: destructure "role" but name it "userRole" locally.
  // This is plain JS destructuring, but TS validates "role" matches UserRole type.

  const roleColors: Record<UserRole, string> = {
    admin: "#ef4444",
    editor: "#f59e0b",
    viewer: "#3b82f6",
  };

  return (
    <span
      style={{
        backgroundColor: roleColors[userRole],
        color: "white",
        padding: "2px 8px",
        borderRadius: "12px",
        fontSize: "0.8rem",
      }}
    >
      {text}
    </span>
  );
}

// ============================================================
// DEMO COMPONENT — combines all patterns above
// ============================================================
export function BasicPropsDemo() {
  const sampleUser: User = {
    id: 1,
    name: "Pera",
    email: "pera@example.com",
    role: "admin",
    isActive: true,
  };

  return (
    <section>
      <h2>Lesson 1: Basic Props Typing</h2>
      <p className="lesson-desc">
        Every component's props should have a TypeScript interface. This gives
        you autocomplete, error checking, and self-documenting code.
      </p>

      <Greeting name="Pera" age={25} />

      <UserCard
        user={sampleUser}
        showEmail={true}
        onSelect={(id) => console.log("Selected user:", id)}
        // 🔑 Try removing "onSelect" — TypeScript will show an error
        // because it's a required prop in UserCardProps!
      />

      <Panel title="I'm a Panel with Children" bordered>
        <p>
          This text is passed as <code>children</code> prop.
        </p>
      </Panel>

      <Alert severity="success">TypeScript is working!</Alert>
      <Alert severity="warning">This is a warning alert.</Alert>

      <div className="example-box">
        <h4>Pattern 4: Union Type Props (Buttons)</h4>
        <Button label="Primary" variant="primary" onClick={() => {}} />
        <Button label="Secondary" variant="secondary" onClick={() => {}} />
        <Button label="Danger" variant="danger" onClick={() => {}} />
        <Button label="Ghost" variant="ghost" onClick={() => {}} />
        <Button label="Disabled" disabled onClick={() => {}} />
      </div>

      <div className="example-box">
        <h4>Pattern 5: Destructured & Renamed Props</h4>
        <Badge text="Admin" role="admin" />{" "}
        <Badge text="Editor" role="editor" />{" "}
        <Badge text="Viewer" role="viewer" />
      </div>
    </section>
  );
}
