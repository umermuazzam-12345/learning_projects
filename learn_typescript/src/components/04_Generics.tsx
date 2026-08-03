import { useState } from "react";

// ============================================================
// 📘 LESSON 4: GENERICS IN REACT COMPONENTS
// ============================================================
// Generics make components REUSABLE for any data type.
// Think of generics as "type parameters" — just like function
// parameters but for TYPES.
//
// In plain React, you'd create a list component and pass "any" data.
// With generics, the component stays type-safe no matter what data
// you pass to it!
// ============================================================

// ============================================================
// CONCEPT 1: Generic List Component
// ============================================================
// <T> is a type variable. When you USE this component, you
// specify what T is, and TypeScript enforces it everywhere.

// The "extends" constraint means T must have at least an "id" field
interface ListProps<T extends { id: number | string }> {
  items: T[]; // Array of whatever type T is
  renderItem: (item: T) => React.ReactNode; // Function to render each item
  onSelect?: (item: T) => void; // Optional callback with full type info
  emptyMessage?: string;
}

// 🔑 The component itself is generic — notice <T extends { id: ... }>
// This makes the component work with ANY type that has an id field!
function GenericList<T extends { id: number | string }>({
  items,
  renderItem,
  onSelect,
  emptyMessage = "No items found",
}: ListProps<T>) {
  if (items.length === 0) {
    return <p style={{ color: "#9ca3af" }}>{emptyMessage}</p>;
  }

  return (
    <ul style={{ listStyle: "none", padding: 0 }}>
      {items.map((item) => (
        <li
          key={item.id}
          onClick={() => onSelect?.(item)}
          style={{
            padding: "8px 12px",
            margin: "4px 0",
            backgroundColor: "#f9fafb",
            borderRadius: "4px",
            cursor: onSelect ? "pointer" : "default",
          }}
        >
          {renderItem(item)}
        </li>
      ))}
    </ul>
  );
}

// ============================================================
// CONCEPT 2: Generic Select/Dropdown Component
// ============================================================
// A type-safe select component that works with any option type.

interface SelectOption<V extends string | number> {
  label: string;
  value: V; // The value type is generic!
}

interface GenericSelectProps<V extends string | number> {
  options: SelectOption<V>[];
  value: V;
  onChange: (value: V) => void; // Callback returns the EXACT type, not just string
  placeholder?: string;
}

function GenericSelect<V extends string | number>({
  options,
  value,
  onChange,
  placeholder,
}: GenericSelectProps<V>) {
  return (
    <select
      value={value}
      onChange={(e) => {
        // 🔑 We need to cast because <select> always gives us string.
        // "as unknown as V" is a double assertion — first to unknown, then to V.
        // This is needed when TypeScript can't verify the cast directly.
        const newValue = e.target.value as unknown as V;
        onChange(newValue);
      }}
      className="demo-input"
    >
      {placeholder && (
        <option value="" disabled>
          {placeholder}
        </option>
      )}
      {options.map((opt) => (
        <option key={opt.value} value={opt.value}>
          {opt.label}
        </option>
      ))}
    </select>
  );
}

// ============================================================
// CONCEPT 3: Generic Table Component
// ============================================================
// A fully generic, reusable table that works with any data shape.

interface Column<T> {
  key: keyof T; // 🔑 "keyof T" means "any property name of T"
  header: string;
  render?: (value: T[keyof T], item: T) => React.ReactNode;
  // 🔑 T[keyof T] means "the type of any value in T"
}

interface TableProps<T extends { id: number | string }> {
  data: T[];
  columns: Column<T>[];
}

function GenericTable<T extends { id: number | string }>({
  data,
  columns,
}: TableProps<T>) {
  return (
    <table style={{ width: "100%", borderCollapse: "collapse" }}>
      <thead>
        <tr>
          {columns.map((col) => (
            <th
              key={String(col.key)}
              style={{
                textAlign: "left",
                padding: "8px",
                borderBottom: "2px solid #e5e7eb",
                fontWeight: 600,
              }}
            >
              {col.header}
            </th>
          ))}
        </tr>
      </thead>
      <tbody>
        {data.map((item) => (
          <tr key={item.id}>
            {columns.map((col) => (
              <td
                key={String(col.key)}
                style={{
                  padding: "8px",
                  borderBottom: "1px solid #f3f4f6",
                }}
              >
                {col.render
                  ? col.render(item[col.key], item)
                  : String(item[col.key])}
              </td>
            ))}
          </tr>
        ))}
      </tbody>
    </table>
  );
}

// ============================================================
// CONCEPT 4: Generic Hook Pattern (shown inline)
// ============================================================
// You can also make custom hooks generic. Here's a simple example
// of a generic "useSelection" pattern.

function useSelection<T extends { id: number | string }>(
  items: T[]
): {
  // 🔑 The return type is explicitly typed as an object
  selected: T | null;
  select: (id: number | string) => void;
  clear: () => void;
} {
  const [selected, setSelected] = useState<T | null>(null);

  const select = (id: number | string) => {
    const found = items.find((item) => item.id === id) ?? null;
    setSelected(found);
  };

  const clear = () => setSelected(null);

  return { selected, select, clear };
}

// ============================================================
// DEMO COMPONENT
// ============================================================
// Now let's USE all these generic components with DIFFERENT data types!

// Some sample data types
interface UserData {
  id: number;
  name: string;
  email: string;
  age: number;
}

interface ProductData {
  id: string;
  title: string;
  price: number;
  category: string;
}

export function GenericsDemo() {
  // Sample data
  const users: UserData[] = [
    { id: 1, name: "Alice", email: "alice@mail.com", age: 28 },
    { id: 2, name: "Bob", email: "bob@mail.com", age: 34 },
    { id: 3, name: "Charlie", email: "charlie@mail.com", age: 22 },
  ];

  const products: ProductData[] = [
    { id: "p1", title: "Laptop", price: 999, category: "Electronics" },
    { id: "p2", title: "T-Shirt", price: 29, category: "Clothing" },
    { id: "p3", title: "TypeScript Book", price: 49, category: "Books" },
  ];

  // Generic hook usage
  const userSelection = useSelection(users);
  const productSelection = useSelection(products);

  // State for generic select
  const [selectedSize, setSelectedSize] = useState<"S" | "M" | "L" | "XL">("M");
  const [selectedCount, setSelectedCount] = useState<number>(1);

  return (
    <section>
      <h2>Lesson 4: Generics in React</h2>
      <p className="lesson-desc">
        Generics make components reusable across different data types while
        keeping full type safety. The same component works with users, products,
        or any data — TypeScript enforces correctness for each.
      </p>

      {/* --- Generic List with Users --- */}
      <div className="example-box">
        <h4>Generic List — with UserData</h4>
        <p className="code-hint">
          <code>{'<GenericList<UserData> items={users} />'}</code>
        </p>
        <GenericList<UserData>
          // 🔑 <UserData> tells TypeScript that T = UserData for this instance.
          // Now "item" in renderItem is typed as UserData!
          items={users}
          renderItem={(item) => (
            <span>
              {item.name} — {item.email} (age: {item.age})
              {/* 🔑 Try typing "item." — you'll get autocomplete for name, email, age! */}
            </span>
          )}
          onSelect={(user) => userSelection.select(user.id)}
        />
        {userSelection.selected && (
          <p>
            Selected user: <strong>{userSelection.selected.name}</strong>{" "}
            <button onClick={userSelection.clear} className="demo-btn">
              Clear
            </button>
          </p>
        )}
      </div>

      {/* --- Same Generic List with Products --- */}
      <div className="example-box">
        <h4>Same Generic List — with ProductData</h4>
        <p className="code-hint">
          <code>{'<GenericList<ProductData> items={products} />'}</code>
        </p>
        <GenericList<ProductData>
          // 🔑 SAME component, DIFFERENT type! TypeScript adapts automatically.
          items={products}
          renderItem={(item) => (
            <span>
              {item.title} — ${item.price} ({item.category})
              {/* 🔑 Here "item" is ProductData. "item.name" would be an ERROR! */}
            </span>
          )}
          onSelect={(product) => productSelection.select(product.id)}
        />
        {productSelection.selected && (
          <p>
            Selected product: <strong>{productSelection.selected.title}</strong>{" "}
            <button onClick={productSelection.clear} className="demo-btn">
              Clear
            </button>
          </p>
        )}
      </div>

      {/* --- Generic Select --- */}
      <div className="example-box">
        <h4>Generic Select — Type-safe dropdowns</h4>
        <div style={{ display: "flex", gap: "16px", alignItems: "center" }}>
          <div>
            <label>Size (string values): </label>
            <GenericSelect<"S" | "M" | "L" | "XL">
              options={[
                { label: "Small", value: "S" },
                { label: "Medium", value: "M" },
                { label: "Large", value: "L" },
                { label: "Extra Large", value: "XL" },
              ]}
              value={selectedSize}
              onChange={setSelectedSize}
              // 🔑 onChange receives the exact type "S" | "M" | "L" | "XL"
              // Not just "string"! Full type safety in the callback.
            />
            <span> → Selected: {selectedSize}</span>
          </div>
          <div>
            <label>Quantity (number values): </label>
            <GenericSelect<number>
              options={[
                { label: "1 item", value: 1 },
                { label: "5 items", value: 5 },
                { label: "10 items", value: 10 },
              ]}
              value={selectedCount}
              onChange={setSelectedCount}
              // 🔑 Same component, but now onChange gives us number, not string!
            />
            <span> → Selected: {selectedCount}</span>
          </div>
        </div>
      </div>

      {/* --- Generic Table --- */}
      <div className="example-box">
        <h4>Generic Table — with UserData</h4>
        <p className="code-hint">
          <code>keyof UserData = "id" | "name" | "email" | "age"</code> — only
          valid keys allowed in column definitions!
        </p>
        <GenericTable<UserData>
          data={users}
          columns={[
            { key: "name", header: "Name" },
            { key: "email", header: "Email" },
            {
              key: "age",
              header: "Age",
              // Custom render function — value is typed!
              render: (value) => (
                <strong>{value as number} years</strong>
              ),
            },
            // 🔑 { key: "nonexistent", header: "X" } would be a TypeScript ERROR!
            // Because "nonexistent" is not keyof UserData.
          ]}
        />
      </div>

      {/* --- Generic Table with Products --- */}
      <div className="example-box">
        <h4>Same Generic Table — with ProductData</h4>
        <GenericTable<ProductData>
          data={products}
          columns={[
            { key: "title", header: "Product" },
            { key: "category", header: "Category" },
            {
              key: "price",
              header: "Price",
              render: (value) => <strong>${String(value)}</strong>,
            },
          ]}
        />
      </div>
    </section>
  );
}
