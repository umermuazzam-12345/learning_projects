import type { User, UserRole } from "../types";
import { ProductCategory } from "../types";
// 🔑 "import type" for pure types (User, UserRole).
// Regular import for ProductCategory because it's a RUNTIME VALUE (const object)
// that we use both as a type AND a value.

// ============================================================
// 📘 LESSON 8: UTILITY TYPES IN PRACTICE
// ============================================================
// TypeScript has built-in utility types that TRANSFORM other types.
// This lesson shows how to use them in real React scenarios.
// ============================================================

// ============================================================
// 1. Partial<T> — All properties become optional
// ============================================================
// 🔑 USE CASE: Edit forms where not all fields are filled yet

interface EditUserFormProps {
  initialData: User;
  onSave: (updates: Partial<User>) => void;
  // 🔑 Partial<User> means we can submit { name: "new" } without providing
  // ALL User fields. Perfect for PATCH/partial updates!
}

function EditUserForm({ initialData, onSave }: EditUserFormProps) {
  // In a real app, you'd use state here. This is simplified.
  return (
    <div>
      <p>
        Editing: <strong>{initialData.name}</strong>
      </p>
      <button
        className="demo-btn"
        onClick={() =>
          onSave({ name: "Updated Name" })
          // 🔑 Only sending "name" — Partial allows this!
          // Without Partial, TypeScript would require ALL User fields.
        }
      >
        Save (partial update)
      </button>
    </div>
  );
}

// ============================================================
// 2. Pick<T, Keys> — Select specific properties
// ============================================================
// 🔑 USE CASE: Components that only need a FEW fields from a big type

// Instead of passing the ENTIRE User object to a small avatar component,
// we pick ONLY what we need:
type AvatarProps = Pick<User, "name" | "avatar">;
// Result: { name: string; avatar?: string }

function UserAvatar({ name, avatar }: AvatarProps) {
  return (
    <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
      <div
        style={{
          width: "40px",
          height: "40px",
          borderRadius: "50%",
          backgroundColor: "#e5e7eb",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          fontWeight: "bold",
          color: "#4f46e5",
        }}
      >
        {avatar ? "🖼️" : name.charAt(0).toUpperCase()}
      </div>
      <span>{name}</span>
    </div>
  );
}

// ============================================================
// 3. Omit<T, Keys> — Remove specific properties
// ============================================================
// 🔑 USE CASE: Creating a new entity (server assigns the ID)

type CreateUserPayload = Omit<User, "id">;
// Result: User WITHOUT "id" — because the server generates it

// type PublicUserProfile = Omit<User, "email" | "isActive">;
// Result: User WITHOUT email or isActive — hide sensitive/internal data

function CreateUserPreview({ payload }: { payload: CreateUserPayload }) {
  return (
    <div>
      <p>
        New user: <strong>{payload.name}</strong> ({payload.role})
      </p>
      {/* payload.id would be an ERROR — Omit removed it! */}
    </div>
  );
}

// ============================================================
// 4. Record<Keys, Value> — Create a typed dictionary/map
// ============================================================
// 🔑 USE CASE: Lookup maps, config objects, grouped data

// Map every UserRole to a description
const roleDescriptions: Record<UserRole, string> = {
  admin: "Full access to all resources",
  editor: "Can create and edit content",
  viewer: "Read-only access",
  // 🔑 If you ADD a new role to UserRole, TypeScript will ERROR here
  // until you add its description. This is EXHAUSTIVENESS checking!
};

// Map every ProductCategory to an emoji
const categoryEmojis: Record<ProductCategory, string> = {
  [ProductCategory.Electronics]: "💻",
  [ProductCategory.Clothing]: "👕",
  [ProductCategory.Books]: "📚",
  [ProductCategory.Food]: "🍕",
  [ProductCategory.Toys]: "🧸",
};

// ============================================================
// 5. Readonly<T> — Make all properties immutable
// ============================================================
// 🔑 USE CASE: Props that should NEVER be changed, config objects

type ReadonlyConfig = Readonly<{
  apiUrl: string;
  maxItems: number;
  features: string[];
}>;

function ConfigDisplay({ config }: { config: ReadonlyConfig }) {
  // config.apiUrl = "changed"; // ← TypeScript ERROR! It's readonly!
  return (
    <div>
      <p>API: {config.apiUrl}</p>
      <p>Max items: {config.maxItems}</p>
      <p>Features: {config.features.join(", ")}</p>
    </div>
  );
}

// ============================================================
// 6. Extract<T, U> & Exclude<T, U> — Filter union types
// ============================================================
// 🔑 Extract keeps types that MATCH U; Exclude removes types that match U

type AllRoles = "admin" | "editor" | "viewer" | "superadmin" | "moderator";

// Keep only the admin-like roles
type AdminRoles = Extract<AllRoles, "admin" | "superadmin">;
// Result: "admin" | "superadmin"

// Remove admin roles, keep the rest
type NonAdminRoles = Exclude<AllRoles, "admin" | "superadmin">;
// Result: "editor" | "viewer" | "moderator"

function RoleBadge({ role, isAdmin }: { role: string; isAdmin: boolean }) {
  return (
    <span
      style={{
        backgroundColor: isAdmin ? "#fef2f2" : "#f0fdf4",
        color: isAdmin ? "#dc2626" : "#16a34a",
        padding: "2px 8px",
        borderRadius: "12px",
        fontSize: "0.8rem",
        marginRight: "4px",
      }}
    >
      {role}
    </span>
  );
}

// ============================================================
// 7. ReturnType<T> & Parameters<T> — Extract function types
// ============================================================
// 🔑 USE CASE: When you want the type of a function's return or params
// without defining it separately

function createUser(name: string, email: string, role: UserRole) {
  return {
    id: Math.random(),
    name,
    email,
    role,
    isActive: true,
    createdAt: new Date(),
  };
}

// Extract the return type of createUser
type CreatedUser = ReturnType<typeof createUser>;
// Result: { id: number; name: string; email: string; role: UserRole; isActive: boolean; createdAt: Date }

// Extract the parameter types of createUser
type CreateUserParams = Parameters<typeof createUser>;
// Result: [name: string, email: string, role: UserRole]

// ============================================================
// DEMO COMPONENT
// ============================================================
export function UtilityTypesDemo() {
  const sampleUser: User = {
    id: 1,
    name: "Pera",
    email: "pera@example.com",
    role: "admin",
    isActive: true,
  };

  const newUserPayload: CreateUserPayload = {
    name: "New User",
    email: "new@example.com",
    role: "editor",
    isActive: true,
  };

  const config: ReadonlyConfig = {
    apiUrl: "https://api.example.com",
    maxItems: 50,
    features: ["auth", "dark-mode", "i18n"],
  };

  // Using ReturnType
  const user: CreatedUser = createUser("Alice", "alice@mail.com", "editor");

  // Using Parameters (spreading a tuple as arguments)
  const params: CreateUserParams = ["Bob", "bob@mail.com", "viewer"];
  const user2: CreatedUser = createUser(...params);

  const adminRoles: AdminRoles[] = ["admin", "superadmin"];
  const nonAdminRoles: NonAdminRoles[] = ["editor", "viewer", "moderator"];

  return (
    <section>
      <h2>Lesson 8: Utility Types in Practice</h2>
      <p className="lesson-desc">
        TypeScript's built-in utility types transform existing types. They're
        essential for keeping your React code DRY and type-safe.
      </p>

      {/* Partial */}
      <div className="example-box">
        <h4>1. Partial&lt;User&gt; — Partial updates</h4>
        <p className="code-hint">
          <code>Partial&lt;User&gt;</code> = all User fields become optional.
          Perfect for PATCH operations.
        </p>
        <EditUserForm
          initialData={sampleUser}
          onSave={(updates) => {
            console.log("Partial update:", updates);
            alert(`Updates: ${JSON.stringify(updates)}`);
          }}
        />
      </div>

      {/* Pick */}
      <div className="example-box">
        <h4>2. Pick&lt;User, "name" | "avatar"&gt; — Only specific fields</h4>
        <p className="code-hint">
          Component only receives the fields it actually needs.
        </p>
        <UserAvatar name={sampleUser.name} avatar={sampleUser.avatar} />
      </div>

      {/* Omit */}
      <div className="example-box">
        <h4>3. Omit&lt;User, "id"&gt; — Exclude fields</h4>
        <p className="code-hint">
          For creating new entities where the server assigns the ID.
        </p>
        <CreateUserPreview payload={newUserPayload} />
      </div>

      {/* Record */}
      <div className="example-box">
        <h4>4. Record&lt;UserRole, string&gt; — Typed dictionaries</h4>
        <p className="code-hint">
          Ensures every key in the union has a value. Add a new role → TypeScript
          errors until you add its description!
        </p>
        {(Object.entries(roleDescriptions) as [UserRole, string][]).map(
          ([role, desc]) => (
            <p key={role}>
              <strong>{role}:</strong> {desc}
            </p>
          )
        )}
        <div style={{ marginTop: "8px" }}>
          {(Object.entries(categoryEmojis) as [ProductCategory, string][]).map(
            ([cat, emoji]) => (
              <span key={cat} style={{ marginRight: "12px" }}>
                {emoji} {cat}
              </span>
            )
          )}
        </div>
      </div>

      {/* Readonly */}
      <div className="example-box">
        <h4>5. Readonly&lt;T&gt; — Immutable properties</h4>
        <p className="code-hint">
          <code>config.apiUrl = "x"</code> would be a TypeScript ERROR!
        </p>
        <ConfigDisplay config={config} />
      </div>

      {/* Extract / Exclude */}
      <div className="example-box">
        <h4>6. Extract & Exclude — Filter union types</h4>
        <p className="code-hint">
          <code>Extract&lt;AllRoles, "admin" | "superadmin"&gt;</code> keeps
          matching members.
          <br />
          <code>Exclude&lt;AllRoles, "admin" | "superadmin"&gt;</code> removes
          matching members.
        </p>
        <div>
          <p>Admin roles (Extract):</p>
          {adminRoles.map((r) => (
            <RoleBadge key={r} role={r} isAdmin={true} />
          ))}
        </div>
        <div style={{ marginTop: "8px" }}>
          <p>Non-admin roles (Exclude):</p>
          {nonAdminRoles.map((r) => (
            <RoleBadge key={r} role={r} isAdmin={false} />
          ))}
        </div>
      </div>

      {/* ReturnType / Parameters */}
      <div className="example-box">
        <h4>7. ReturnType & Parameters — Extract from functions</h4>
        <p className="code-hint">
          <code>ReturnType&lt;typeof createUser&gt;</code> extracts the return type.
          <br />
          <code>Parameters&lt;typeof createUser&gt;</code> extracts parameter types
          as a tuple.
        </p>
        <p>
          User 1 (ReturnType): {user.name} — {user.email}
        </p>
        <p>
          User 2 (Parameters spread): {user2.name} — {user2.email}
        </p>
      </div>
    </section>
  );
}
