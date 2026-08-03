// ============================================================
// 📘 TYPESCRIPT TYPES & INTERFACES IN REACT
// ============================================================
// This file is the central place where we define all our types.
// In React + TS projects, you'll typically have a "types" folder
// to keep your type definitions organized.
// ============================================================

// ============================================================
// CONCEPT 1: BASIC TYPES
// ============================================================
// TypeScript has several basic (primitive) types.
// You already know these from plain TypeScript:
// string, number, boolean, null, undefined, any, void, never

// In React, you'll use these to type your component props,
// state, and function parameters.

// ============================================================
// CONCEPT 2: TYPE ALIAS — using the "type" keyword
// ============================================================
// A "type" is a way to name a shape of data.
// Use "type" when you need unions, intersections, or simple shapes.

// Simple type alias for a string literal union (like an enum but simpler)
export type UserRole = "admin" | "editor" | "viewer";

// Type alias for a tuple — fixed-length array with known types at each position
export type Coordinate = [latitude: number, longitude: number];

// Type alias for a function signature
// This describes a function that takes a message string and returns nothing
export type NotifyFunction = (message: string) => void;

// ============================================================
// CONCEPT 3: INTERFACE — using the "interface" keyword
// ============================================================
// An "interface" describes the shape of an OBJECT.
// Interfaces can be extended (inherited) and merged.
//
// 🔑 RULE OF THUMB:
// - Use "interface" for object shapes (props, state, API responses)
// - Use "type" for unions, intersections, primitives, tuples
// Both work in most cases, but this convention is widely followed.

export interface User {
  id: number;
  name: string;
  email: string;
  role: UserRole; // Using our type alias here!
  avatar?: string; // "?" means this property is OPTIONAL
  isActive: boolean;
}

// ============================================================
// CONCEPT 4: EXTENDING INTERFACES
// ============================================================
// Interfaces can extend other interfaces — just like class inheritance.
// This is super useful for building on top of base types.

export interface AdminUser extends User {
  permissions: string[];
  department: string;
}

// You can also extend MULTIPLE interfaces at once
export interface SuperAdmin extends AdminUser {
  canDeleteUsers: boolean;
  auditLog: string[];
}

// ============================================================
// CONCEPT 5: INTERSECTION TYPES (type + type = combined type)
// ============================================================
// The "&" operator combines multiple types into one.
// The result has ALL properties from ALL combined types.

type Timestamps = {
  createdAt: string;
  updatedAt: string;
};

// Now "Product" has its own fields PLUS createdAt and updatedAt
export type Product = {
  id: number;
  name: string;
  price: number;
  description: string;
  inStock: boolean;
  category: ProductCategory;
} & Timestamps;

// ============================================================
// CONCEPT 6: ENUM
// ============================================================
// Enums let you define a set of named constants.
// They're great for values that don't change (statuses, categories, etc.)

// NOTE: Traditional "enum" syntax is not allowed when "erasableSyntaxOnly" is
// enabled in tsconfig (which modern Vite projects use). Instead, we use a
// "const object + type" pattern — this is actually the PREFERRED approach in
// modern TypeScript because it produces no runtime JavaScript overhead.

export const ProductCategory = {
  Electronics: "electronics",
  Clothing: "clothing",
  Books: "books",
  Food: "food",
  Toys: "toys",
} as const;

// 🔑 "typeof ProductCategory" gives us the object type.
// "keyof typeof" gives us the KEYS: "Electronics" | "Clothing" | ...
// "[keyof typeof ...]" gives us the VALUES: "electronics" | "clothing" | ...
export type ProductCategory =
  (typeof ProductCategory)[keyof typeof ProductCategory];
// Result: "electronics" | "clothing" | "books" | "food" | "toys"

// Same pattern for OrderStatus — using numbers
export const OrderStatus = {
  Pending: 0,
  Processing: 1,
  Shipped: 2,
  Delivered: 3,
  Cancelled: 4,
} as const;

export type OrderStatus = (typeof OrderStatus)[keyof typeof OrderStatus];
// Result: 0 | 1 | 2 | 3 | 4

// ============================================================
// CONCEPT 7: UNION TYPES
// ============================================================
// A union type means "this value can be ONE of these types".
// Very useful for props that accept multiple formats.

export type ButtonVariant = "primary" | "secondary" | "danger" | "ghost";
export type ButtonSize = "small" | "medium" | "large";

// Union of different types (not just strings)
export type StringOrNumber = string | number;

// ============================================================
// CONCEPT 8: DISCRIMINATED UNIONS (Tagged Unions)
// ============================================================
// This is one of TypeScript's MOST POWERFUL patterns in React.
// Each variant has a common "tag" field (like "status" below)
// that TypeScript uses to narrow the type automatically.

export type ApiResponse<T> =
  | { status: "loading" } // When loading, no data yet
  | { status: "success"; data: T } // On success, data is present
  | { status: "error"; error: string }; // On error, error message is present

// When you check response.status === "success", TypeScript KNOWS
// that response.data exists. This is called "type narrowing".

// ============================================================
// CONCEPT 9: GENERICS
// ============================================================
// Generics let you create REUSABLE types that work with any data type.
// Think of <T> as a "type variable" — a placeholder for a real type.

// A generic interface for a list response from an API
export interface PaginatedResponse<T> {
  data: T[]; // T[] means "array of whatever type T is"
  total: number;
  page: number;
  pageSize: number;
  hasNextPage: boolean;
}

// A generic type for a key-value pair
export type KeyValuePair<K extends string, V> = {
  key: K;
  value: V;
};

// ============================================================
// CONCEPT 10: UTILITY TYPES (built-in TypeScript helpers)
// ============================================================
// TypeScript provides utility types to transform existing types.
// These are INCREDIBLY useful in React.

// Partial<T> — makes ALL properties optional
export type PartialUser = Partial<User>;
// Result: { id?: number; name?: string; email?: string; ... }
// 🔑 USE CASE: Form state where fields start empty and get filled in

// Required<T> — makes ALL properties required (opposite of Partial)
export type RequiredUser = Required<User>;
// Result: avatar is now required too!

// Pick<T, Keys> — pick only certain properties from a type
export type UserPreview = Pick<User, "id" | "name" | "avatar">;
// Result: { id: number; name: string; avatar?: string }
// 🔑 USE CASE: When a component only needs a few fields from a big type

// Omit<T, Keys> — remove certain properties from a type
export type UserWithoutEmail = Omit<User, "email">;
// Result: everything from User EXCEPT email
// 🔑 USE CASE: When passing data but hiding sensitive fields

// Record<Keys, ValueType> — create an object type with specific key-value pairs
export type UserRolePermissions = Record<UserRole, string[]>;
// Result: { admin: string[]; editor: string[]; viewer: string[] }
// 🔑 USE CASE: Lookup maps / dictionaries

// Readonly<T> — makes all properties readonly (can't be modified)
export type ReadonlyUser = Readonly<User>;
// 🔑 USE CASE: Props that should never be mutated

// ============================================================
// CONCEPT 11: TYPE FOR REACT COMPONENT PROPS
// ============================================================
// This is the BREAD AND BUTTER of TypeScript in React.
// Every component's props should be typed.

export interface ButtonProps {
  label: string;
  variant?: ButtonVariant; // Optional with default
  size?: ButtonSize;
  disabled?: boolean;
  onClick: () => void; // Function that takes nothing and returns nothing
  icon?: React.ReactNode; // React.ReactNode = any renderable React content
}

// Props with children — use React.PropsWithChildren or define manually
export interface CardProps {
  title: string;
  subtitle?: string;
  footer?: React.ReactNode;
}
// When used with React.PropsWithChildren<CardProps>,
// it automatically adds: children?: React.ReactNode

// ============================================================
// CONCEPT 12: TYPE FOR EVENT HANDLERS
// ============================================================
// React has built-in types for ALL browser events.

export interface FormData {
  username: string;
  email: string;
  password: string;
  role: UserRole;
  agreeToTerms: boolean;
}

// ============================================================
// CONCEPT 13: TYPE FOR REDUCER (useReducer)
// ============================================================
// When using useReducer, you need to type the state AND actions.

export interface TodoItem {
  id: number;
  text: string;
  completed: boolean;
}

export interface TodoState {
  todos: TodoItem[];
  filter: "all" | "active" | "completed";
}

// Discriminated union for actions — each action has a unique "type"
export type TodoAction =
  | { type: "ADD_TODO"; payload: string }
  | { type: "TOGGLE_TODO"; payload: number }
  | { type: "DELETE_TODO"; payload: number }
  | { type: "SET_FILTER"; payload: TodoState["filter"] };
// TodoState["filter"] is an INDEXED ACCESS TYPE — it extracts the type of
// the "filter" property from TodoState. Result: "all" | "active" | "completed"

// ============================================================
// CONCEPT 14: TYPE FOR CONTEXT
// ============================================================

export interface ThemeContextType {
  theme: "light" | "dark";
  toggleTheme: () => void;
  colors: {
    background: string;
    text: string;
    primary: string;
    secondary: string;
    border: string;
  };
}

// ============================================================
// CONCEPT 15: TYPE FOR ASYNC OPERATIONS / API
// ============================================================

export interface ApiError {
  code: number;
  message: string;
  details?: string;
}

// Type for the mock API user response
export interface ApiUser {
  id: number;
  name: string;
  username: string;
  email: string;
  phone: string;
  website: string;
}
