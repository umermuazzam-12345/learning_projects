import { useState } from "react";
import type { FormData, UserRole } from "../types";

// ============================================================
// 📘 LESSON 2: EVENT HANDLING WITH TYPESCRIPT
// ============================================================
// In plain React, event handlers just work with no type info.
// With TypeScript, React provides types for EVERY event:
//   - React.MouseEvent
//   - React.ChangeEvent
//   - React.FormEvent
//   - React.KeyboardEvent
//   - React.FocusEvent
//   - React.DragEvent
//   ... and more!
//
// Each event type is GENERIC — you specify which HTML element
// triggers it: React.ChangeEvent<HTMLInputElement>
// ============================================================

export function EventHandlingDemo() {
  const [formData, setFormData] = useState<FormData>({
    // 🔑 useState<FormData> tells TypeScript the STATE shape.
    // Now "formData" is typed as FormData, and setFormData only accepts FormData.
    username: "",
    email: "",
    password: "",
    role: "viewer",
    agreeToTerms: false,
  });

  const [clickInfo, setClickInfo] = useState<string>("");
  const [keyInfo, setKeyInfo] = useState<string>("");

  // ----- EVENT TYPE 1: onClick (React.MouseEvent) -----
  // MouseEvent is generic over the HTML element type.
  // For a <button>, it's React.MouseEvent<HTMLButtonElement>.
  // For a <div>, it'd be React.MouseEvent<HTMLDivElement>.
  const handleClick = (event: React.MouseEvent<HTMLButtonElement>) => {
    // TypeScript now knows about all MouseEvent properties:
    // event.clientX, event.clientY, event.target, event.currentTarget, etc.
    setClickInfo(
      `Clicked at position: (${event.clientX}, ${event.clientY})`
    );
  };

  // ----- EVENT TYPE 2: onChange for <input> (React.ChangeEvent) -----
  // ChangeEvent<HTMLInputElement> gives you access to event.target.value
  const handleInputChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value, type, checked } = event.target;
    // 🔑 TypeScript knows event.target is HTMLInputElement,
    // so .value, .name, .type, .checked are all available!

    setFormData((prev) => ({
      ...prev,
      // For checkboxes, use "checked"; for text inputs, use "value"
      [name]: type === "checkbox" ? checked : value,
    }));
  };

  // ----- EVENT TYPE 3: onChange for <select> (React.ChangeEvent) -----
  // Notice: <select> uses HTMLSelectElement, not HTMLInputElement!
  const handleSelectChange = (
    event: React.ChangeEvent<HTMLSelectElement>
  ) => {
    // 🔑 event.target.value is typed as string.
    // We use "as UserRole" to tell TypeScript we know it's a valid UserRole.
    // This is called a TYPE ASSERTION.
    setFormData((prev) => ({
      ...prev,
      role: event.target.value as UserRole,
    }));
  };

  // ----- EVENT TYPE 4: onSubmit (React.FormEvent) -----
  // FormEvent is used for form submissions.
  const handleSubmit = (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault(); // Prevent page reload, same as plain React

    // 🔑 At this point, formData is fully typed as FormData.
    // TypeScript knows every field and its type.
    console.log("Form submitted with data:", formData);
    alert(`Form submitted!\n${JSON.stringify(formData, null, 2)}`);
  };

  // ----- EVENT TYPE 5: onKeyDown (React.KeyboardEvent) -----
  const handleKeyDown = (event: React.KeyboardEvent<HTMLInputElement>) => {
    // TypeScript knows about event.key, event.code, event.altKey, etc.
    setKeyInfo(`Key pressed: ${event.key} (code: ${event.code})`);

    if (event.key === "Enter") {
      console.log("Enter was pressed!");
    }
  };

  // ----- EVENT TYPE 6: Inline event handlers -----
  // You don't always need a separate function.
  // TypeScript infers the event type from the JSX element!

  return (
    <section>
      <h2>Lesson 2: Event Handling with TypeScript</h2>
      <p className="lesson-desc">
        React provides TypeScript types for every DOM event. The pattern is{" "}
        <code>React.EventType&lt;HTMLElementType&gt;</code>.
      </p>

      {/* ----- Mouse Event Demo ----- */}
      <div className="example-box">
        <h4>MouseEvent&lt;HTMLButtonElement&gt;</h4>
        <button onClick={handleClick} className="demo-btn">
          Click me to see mouse position
        </button>
        {clickInfo && <p>{clickInfo}</p>}
      </div>

      {/* ----- Keyboard Event Demo ----- */}
      <div className="example-box">
        <h4>KeyboardEvent&lt;HTMLInputElement&gt;</h4>
        <input
          type="text"
          placeholder="Press any key..."
          onKeyDown={handleKeyDown}
          className="demo-input"
        />
        {keyInfo && <p>{keyInfo}</p>}
      </div>

      {/* ----- Form Event Demo ----- */}
      <div className="example-box">
        <h4>FormEvent, ChangeEvent&lt;HTMLInputElement | HTMLSelectElement&gt;</h4>
        <form onSubmit={handleSubmit}>
          <div className="form-grid">
            <div>
              <label>Username:</label>
              <input
                type="text"
                name="username"
                value={formData.username}
                onChange={handleInputChange}
                className="demo-input"
              />
            </div>

            <div>
              <label>Email:</label>
              <input
                type="email"
                name="email"
                value={formData.email}
                onChange={handleInputChange}
                className="demo-input"
              />
            </div>

            <div>
              <label>Password:</label>
              <input
                type="password"
                name="password"
                value={formData.password}
                onChange={handleInputChange}
                className="demo-input"
              />
            </div>

            <div>
              <label>Role:</label>
              {/* 🔑 Notice: <select> uses handleSelectChange with HTMLSelectElement */}
              <select
                name="role"
                value={formData.role}
                onChange={handleSelectChange}
                className="demo-input"
              >
                <option value="admin">Admin</option>
                <option value="editor">Editor</option>
                <option value="viewer">Viewer</option>
              </select>
            </div>

            <div>
              <label>
                <input
                  type="checkbox"
                  name="agreeToTerms"
                  checked={formData.agreeToTerms}
                  onChange={handleInputChange}
                />
                {" "}I agree to terms
              </label>
            </div>
          </div>

          <button type="submit" className="demo-btn" style={{ marginTop: "12px" }}>
            Submit Form
          </button>
        </form>

        {/* ----- Inline Event Handler Demo ----- */}
        <div style={{ marginTop: "12px" }}>
          <h4>Inline Event Handler (TypeScript infers the type!)</h4>
          <button
            className="demo-btn"
            onMouseEnter={(e) => {
              // 🔑 HOVER HERE IN YOUR IDE!
              // TypeScript automatically infers "e" as React.MouseEvent<HTMLButtonElement>
              // You don't need to type it manually when it's inline!
              console.log("Mouse entered at:", e.clientX);
            }}
          >
            Hover me (check console)
          </button>
        </div>
      </div>
    </section>
  );
}
