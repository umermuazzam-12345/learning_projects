import { useState } from "react";
import { useApi, useLocalStorage, useDebounce, useToggle } from "../hooks/useApi";
import type { ApiUser } from "../types";

// ============================================================
// 📘 LESSON 6 (continued): USING CUSTOM TYPED HOOKS
// ============================================================
// This component demonstrates consuming our custom typed hooks.
// Notice how TypeScript provides full autocomplete and safety.
// ============================================================

export function CustomHooksDemo() {
  // ============================================================
  // Using useApi<T> — fetches data from a public API
  // ============================================================
  // 🔑 useApi<ApiUser[]> tells the hook that the response data is ApiUser[]
  // Now response.data (when status is "success") is typed as ApiUser[]!
  const { response: usersResponse, refetch } = useApi<ApiUser[]>(
    "https://jsonplaceholder.typicode.com/users"
  );

  // ============================================================
  // Using useLocalStorage<T>
  // ============================================================
  // 🔑 useLocalStorage<string> — value is string, setter only accepts string
  const [savedName, setSavedName] = useLocalStorage<string>(
    "demo-name",
    "TypeScript Learner"
  );

  // 🔑 useLocalStorage with a complex type
  const [settings, setSettings] = useLocalStorage<{
    fontSize: number;
    darkMode: boolean;
  }>("demo-settings", { fontSize: 14, darkMode: false });

  // ============================================================
  // Using useDebounce<T>
  // ============================================================
  const [searchTerm, setSearchTerm] = useState<string>("");
  // 🔑 useDebounce<string> — delays the value by 500ms
  const debouncedSearch = useDebounce<string>(searchTerm, 500);

  // ============================================================
  // Using useToggle
  // ============================================================
  // 🔑 Returns [boolean, () => void] — fully typed tuple
  const [isExpanded, toggleExpanded] = useToggle(false);

  return (
    <section>
      <h2>Lesson 6: Custom Hooks with TypeScript</h2>
      <p className="lesson-desc">
        Custom hooks follow the same typing rules as functions. Use generics to
        make hooks reusable across different data types.
      </p>

      {/* --- useApi Demo --- */}
      <div className="example-box">
        <h4>useApi&lt;ApiUser[]&gt; — Generic fetch hook</h4>

        {/* 🔑 DISCRIMINATED UNION IN ACTION!
            We check response.status and TypeScript narrows the type.
            Inside status === "success", TypeScript KNOWS data exists! */}
        {usersResponse.status === "loading" && <p>Loading users...</p>}

        {usersResponse.status === "error" && (
          <p style={{ color: "#ef4444" }}>
            Error: {usersResponse.error}
            {/* 🔑 TypeScript knows .error exists because status is "error" */}
          </p>
        )}

        {usersResponse.status === "success" && (
          <div>
            <p>
              Loaded <strong>{usersResponse.data.length}</strong> users from API:
              {/* 🔑 TypeScript knows .data exists because status is "success" */}
            </p>
            <ul>
              {usersResponse.data.slice(0, 5).map((user) => (
                // 🔑 "user" is typed as ApiUser — full autocomplete!
                <li key={user.id}>
                  {user.name} ({user.email}) — {user.website}
                </li>
              ))}
            </ul>
          </div>
        )}

        <button className="demo-btn" onClick={refetch}>
          Refetch
        </button>
      </div>

      {/* --- useLocalStorage Demo --- */}
      <div className="example-box">
        <h4>useLocalStorage&lt;string&gt; — Persistent state</h4>
        <div>
          <label>Your name (persisted to localStorage): </label>
          <input
            className="demo-input"
            value={savedName}
            onChange={(e) => setSavedName(e.target.value)}
            // 🔑 setSavedName only accepts string — type-safe!
          />
          <p>Saved name: {savedName}</p>
          <p className="code-hint">
            Refresh the page — the value will persist!
          </p>
        </div>

        <div style={{ marginTop: "12px" }}>
          <h4>useLocalStorage with complex type</h4>
          <label>Font size: {settings.fontSize}px </label>
          <input
            type="range"
            min={10}
            max={24}
            value={settings.fontSize}
            onChange={(e) =>
              // 🔑 Using the callback form of the setter
              setSettings((prev) => ({
                ...prev,
                fontSize: Number(e.target.value),
              }))
            }
          />
          <br />
          <label>
            <input
              type="checkbox"
              checked={settings.darkMode}
              onChange={(e) =>
                setSettings((prev) => ({
                  ...prev,
                  darkMode: e.target.checked,
                }))
              }
            />{" "}
            Dark mode: {settings.darkMode ? "ON" : "OFF"}
          </label>
        </div>
      </div>

      {/* --- useDebounce Demo --- */}
      <div className="example-box">
        <h4>useDebounce&lt;string&gt; — Debounced search input</h4>
        <input
          className="demo-input"
          placeholder="Type to search (500ms debounce)..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
        />
        <p>
          Raw input: <code>{searchTerm || "(empty)"}</code>
        </p>
        <p>
          Debounced (500ms): <code>{debouncedSearch || "(empty)"}</code>
        </p>
        <p className="code-hint">
          Notice the debounced value updates 500ms after you stop typing!
        </p>
      </div>

      {/* --- useToggle Demo --- */}
      <div className="example-box">
        <h4>useToggle — Simple boolean toggle</h4>
        <button className="demo-btn" onClick={toggleExpanded}>
          {isExpanded ? "Collapse" : "Expand"} Details
        </button>
        {isExpanded && (
          <div
            style={{
              marginTop: "8px",
              padding: "12px",
              backgroundColor: "#f0fdf4",
              borderRadius: "4px",
            }}
          >
            <p>
              This content is toggled! The <code>useToggle</code> hook returns a{" "}
              <code>[boolean, () =&gt; void]</code> tuple — fully typed and
              simple to use.
            </p>
          </div>
        )}
      </div>
    </section>
  );
}
