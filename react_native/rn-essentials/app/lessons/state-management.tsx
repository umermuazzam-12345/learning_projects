import { useState, useReducer, createContext, useContext, ReactNode } from 'react';
import { View, Text, Pressable, FlatList, TextInput, StyleSheet } from 'react-native';
import { Stack } from 'expo-router';
import { LessonScreen } from '@/components/LessonScreen';
import { Section } from '@/components/Section';
import { DemoBox } from '@/components/DemoBox';
import { InfoBox } from '@/components/InfoBox';
import { useTheme } from '@/context/ThemeContext';

// ── useReducer: Todo App ──

interface Todo {
  id: number;
  text: string;
  done: boolean;
}

type TodoAction =
  | { type: 'ADD'; text: string }
  | { type: 'TOGGLE'; id: number }
  | { type: 'DELETE'; id: number }
  | { type: 'CLEAR_DONE' };

function todoReducer(state: Todo[], action: TodoAction): Todo[] {
  switch (action.type) {
    case 'ADD':
      return [...state, { id: Date.now(), text: action.text, done: false }];
    case 'TOGGLE':
      return state.map((t) => (t.id === action.id ? { ...t, done: !t.done } : t));
    case 'DELETE':
      return state.filter((t) => t.id !== action.id);
    case 'CLEAR_DONE':
      return state.filter((t) => !t.done);
  }
}

// ── Context API Demo ──

interface CartItem {
  id: number;
  name: string;
  price: number;
}

interface CartContextValue {
  items: CartItem[];
  addItem: (item: CartItem) => void;
  removeItem: (id: number) => void;
  total: number;
}

const CartContext = createContext<CartContextValue | null>(null);

function CartProvider({ children }: { children: ReactNode }) {
  const [items, setItems] = useState<CartItem[]>([]);
  const addItem = (item: CartItem) => setItems((prev) => [...prev, item]);
  const removeItem = (id: number) => setItems((prev) => prev.filter((i) => i.id !== id));
  const total = items.reduce((sum, i) => sum + i.price, 0);
  return (
    <CartContext.Provider value={{ items, addItem, removeItem, total }}>
      {children}
    </CartContext.Provider>
  );
}

function useCart() {
  const ctx = useContext(CartContext);
  if (!ctx) throw new Error('useCart must be inside CartProvider');
  return ctx;
}

const PRODUCTS: CartItem[] = [
  { id: 1, name: 'React Native Course', price: 29 },
  { id: 2, name: 'TypeScript Handbook', price: 19 },
  { id: 3, name: 'Expo Pro License', price: 49 },
];

function ProductList() {
  const { theme } = useTheme();
  const { addItem, items } = useCart();
  return (
    <View style={{ gap: 8 }}>
      {PRODUCTS.map((p) => {
        const inCart = items.some((i) => i.id === p.id);
        return (
          <Pressable
            key={p.id}
            onPress={() => !inCart && addItem(p)}
            style={[styles.productRow, { borderColor: theme.border, opacity: inCart ? 0.5 : 1 }]}
          >
            <Text style={[styles.productName, { color: theme.text }]}>{p.name}</Text>
            <Text style={[styles.productPrice, { color: theme.success }]}>${p.price}</Text>
          </Pressable>
        );
      })}
    </View>
  );
}

function CartSummary() {
  const { theme } = useTheme();
  const { items, removeItem, total } = useCart();
  if (items.length === 0) {
    return <Text style={{ color: theme.textTertiary, textAlign: 'center' }}>Cart is empty</Text>;
  }
  return (
    <View style={{ gap: 6 }}>
      {items.map((item) => (
        <View key={item.id} style={styles.cartRow}>
          <Text style={{ color: theme.text, flex: 1 }}>{item.name}</Text>
          <Pressable onPress={() => removeItem(item.id)}>
            <Text style={{ color: theme.error, fontWeight: '700' }}>Remove</Text>
          </Pressable>
        </View>
      ))}
      <View style={[styles.totalRow, { borderTopColor: theme.border }]}>
        <Text style={[styles.totalLabel, { color: theme.text }]}>Total</Text>
        <Text style={[styles.totalValue, { color: theme.primary }]}>${total}</Text>
      </View>
    </View>
  );
}

export default function StateManagementLesson() {
  const { theme } = useTheme();

  // ── useState demo
  const [count, setCount] = useState(0);

  // ── useReducer demo
  const [todos, dispatch] = useReducer(todoReducer, [
    { id: 1, text: 'Learn useState', done: true },
    { id: 2, text: 'Learn useReducer', done: false },
    { id: 3, text: 'Learn Context', done: false },
  ]);
  const [newTodo, setNewTodo] = useState('');

  const doneCount = todos.filter((t) => t.done).length;

  return (
    <>
      <Stack.Screen options={{ title: '06 · State Management' }} />
      <LessonScreen>
        {/* ── useState ── */}
        <Section
          title="useState"
          description="The simplest hook — holds a single value. Good for local, independent state."
        >
          <DemoBox label="Counter">
            <Text style={[styles.counterValue, { color: theme.text }]}>{count}</Text>
            <View style={styles.counterActions}>
              <Pressable
                onPress={() => setCount((c) => c - 1)}
                style={[styles.counterBtn, { backgroundColor: theme.error }]}
              >
                <Text style={styles.counterBtnText}>−</Text>
              </Pressable>
              <Pressable
                onPress={() => setCount(0)}
                style={[styles.counterBtn, { backgroundColor: theme.textTertiary }]}
              >
                <Text style={styles.counterBtnText}>Reset</Text>
              </Pressable>
              <Pressable
                onPress={() => setCount((c) => c + 1)}
                style={[styles.counterBtn, { backgroundColor: theme.success }]}
              >
                <Text style={styles.counterBtnText}>+</Text>
              </Pressable>
            </View>
          </DemoBox>
          <DemoBox label="When to Use">
            <Text style={{ color: theme.textSecondary, lineHeight: 20 }}>
              • Simple, independent values (toggle, input text, selected tab){'\n'}
              • State that doesn't need complex update logic{'\n'}
              • Updater function form: setCount(c =&gt; c + 1) prevents stale closures
            </Text>
          </DemoBox>
          <InfoBox
            title="useState Mental Model"
            items={[
              'Think of useState as a labeled box that holds one value',
              'When you call the setter, React swaps the value AND re-renders the component',
              'Each render gets its own "snapshot" of that value -- it never mutates in place',
              'This is why console.log right after setState still shows the old value',
            ]}
          />
          <InfoBox
            variant="tip"
            title="Always Use the Updater Form"
            items={[
              'setCount(c => c + 1) reads the LATEST value -- safe in async code and effects',
              'setCount(count + 1) captures count at render time -- can go stale in closures',
              'Rule of thumb: if the new value depends on the old value, use the updater form',
              'Same pattern you know from React on the web -- nothing new here',
            ]}
          />
        </Section>

        {/* ── useReducer ── */}
        <Section
          title="useReducer"
          description="Better than useState when state has multiple sub-values or complex transitions. Like Redux, but local."
        >
          <DemoBox label={`Todo App · ${doneCount}/${todos.length} done`}>
            <View style={styles.addRow}>
              <TextInput
                style={[styles.todoInput, { color: theme.text, borderColor: theme.border, backgroundColor: theme.surface }]}
                placeholder="Add a todo..."
                placeholderTextColor={theme.textTertiary}
                value={newTodo}
                onChangeText={setNewTodo}
                onSubmitEditing={() => {
                  if (newTodo.trim()) {
                    dispatch({ type: 'ADD', text: newTodo.trim() });
                    setNewTodo('');
                  }
                }}
              />
              <Pressable
                onPress={() => {
                  if (newTodo.trim()) {
                    dispatch({ type: 'ADD', text: newTodo.trim() });
                    setNewTodo('');
                  }
                }}
                style={[styles.addBtn, { backgroundColor: theme.primary }]}
              >
                <Text style={styles.addBtnText}>Add</Text>
              </Pressable>
            </View>

            {todos.map((todo) => (
              <Pressable
                key={todo.id}
                onPress={() => dispatch({ type: 'TOGGLE', id: todo.id })}
                onLongPress={() => dispatch({ type: 'DELETE', id: todo.id })}
                style={[styles.todoRow, { borderBottomColor: theme.border }]}
              >
                <Text style={{ fontSize: 18 }}>{todo.done ? '☑' : '☐'}</Text>
                <Text
                  style={[
                    styles.todoText,
                    { color: todo.done ? theme.textTertiary : theme.text },
                    todo.done && styles.todoDone,
                  ]}
                >
                  {todo.text}
                </Text>
              </Pressable>
            ))}

            {doneCount > 0 && (
              <Pressable
                onPress={() => dispatch({ type: 'CLEAR_DONE' })}
                style={[styles.clearBtn, { borderColor: theme.error }]}
              >
                <Text style={{ color: theme.error, fontWeight: '600' }}>Clear Completed</Text>
              </Pressable>
            )}
          </DemoBox>
          <InfoBox
            variant="analogy"
            title="useReducer = Local Redux"
            items={[
              'If you\'ve used Redux, useReducer is the same pattern without the global store',
              'Action goes in, new state comes out -- the reducer is a pure function',
              'dispatch({ type: "ADD", text }) is like store.dispatch(addTodo(text))',
              'The big win: all state transitions live in ONE function, easy to test and reason about',
            ]}
          />
          <InfoBox
            variant="tip"
            title="Discriminated Unions for Type Safety"
            items={[
              'The TodoAction type uses a discriminated union -- each action has a unique "type" field',
              'TypeScript narrows the type inside each switch case automatically',
              'In the ADD case, TS knows action.text exists; in TOGGLE, it knows action.id exists',
              'This catches impossible states at compile time -- try dispatching { type: "ADD", id: 1 }',
            ]}
          />
        </Section>

        {/* ── Context API ── */}
        <Section
          title="Context API"
          description="Share state across deeply nested components without prop drilling. Create → Provide → Consume."
        >
          <CartProvider>
            <DemoBox label="Products (tap to add)">
              <ProductList />
            </DemoBox>
            <DemoBox label="Cart (shared via Context)">
              <CartSummary />
            </DemoBox>
          </CartProvider>
          <InfoBox
            title="Context API = Scoped Global State"
            items={[
              'Context is like a "global" variable, but scoped to a subtree of components',
              'Without Context, you\'d have to pass cart data through every component in between (prop drilling)',
              'The pattern: createContext() -> Provider wraps the tree -> useContext() reads anywhere inside',
              'ProductList and CartSummary share cart state without a single prop passed between them',
            ]}
          />
          <InfoBox
            variant="warning"
            title="Context Pitfalls"
            items={[
              'Every component that calls useContext re-renders when the context value changes',
              'Don\'t put everything in one giant context -- split by concern (AuthContext, ThemeContext, etc.)',
              'For high-frequency updates (animations, text input), consider Zustand or Jotai instead',
              'The custom useCart() hook with a null check is a best practice -- crashes early if Provider is missing',
            ]}
          />
        </Section>

        {/* ── Decision Guide ── */}
        <Section
          title="When to Use What"
          description="Pick the right tool for the job."
        >
          <DemoBox>
            {[
              ['useState', 'Simple local state, toggles, form fields'],
              ['useReducer', 'Complex local state, multiple actions, state machine'],
              ['Context', 'Shared state across tree (theme, auth, cart)'],
              ['Zustand/Redux', 'Complex global state, middleware, devtools'],
            ].map(([tool, when]) => (
              <View key={tool} style={[styles.guideRow, { borderBottomColor: theme.border }]}>
                <Text style={[styles.guideTool, { color: theme.primary }]}>{tool}</Text>
                <Text style={[styles.guideWhen, { color: theme.textSecondary }]}>{when}</Text>
              </View>
            ))}
          </DemoBox>
          <InfoBox
            variant="tip"
            title="Quick Decision Checklist"
            items={[
              'One or two independent values? -> useState',
              'Multiple related values or complex transitions? -> useReducer',
              'Several components need the same data? -> Context (or lift state up first)',
              'Complex global state with middleware/devtools? -> Zustand, Redux Toolkit, or Jotai',
              'Start simple (useState), refactor up only when the pain is real',
            ]}
          />
        </Section>
      </LessonScreen>
    </>
  );
}

const styles = StyleSheet.create({
  counterValue: {
    fontSize: 48,
    fontWeight: '800',
    textAlign: 'center',
  },
  counterActions: {
    flexDirection: 'row',
    justifyContent: 'center',
    gap: 12,
    marginTop: 12,
  },
  counterBtn: {
    paddingVertical: 10,
    paddingHorizontal: 20,
    borderRadius: 10,
  },
  counterBtnText: {
    color: '#FFF',
    fontWeight: '700',
    fontSize: 18,
  },
  addRow: {
    flexDirection: 'row',
    gap: 8,
    marginBottom: 8,
  },
  todoInput: {
    flex: 1,
    borderWidth: 1,
    borderRadius: 8,
    paddingHorizontal: 12,
    paddingVertical: 8,
    fontSize: 14,
  },
  addBtn: {
    paddingHorizontal: 16,
    borderRadius: 8,
    justifyContent: 'center',
  },
  addBtnText: {
    color: '#FFF',
    fontWeight: '600',
  },
  todoRow: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: 10,
    borderBottomWidth: 1,
    gap: 10,
  },
  todoText: {
    fontSize: 15,
    flex: 1,
  },
  todoDone: {
    textDecorationLine: 'line-through',
  },
  clearBtn: {
    paddingVertical: 10,
    borderRadius: 8,
    borderWidth: 1,
    alignItems: 'center',
    marginTop: 8,
  },
  productRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 12,
    borderWidth: 1,
    borderRadius: 8,
  },
  productName: {
    fontSize: 14,
    fontWeight: '600',
  },
  productPrice: {
    fontSize: 15,
    fontWeight: '700',
  },
  cartRow: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: 6,
  },
  totalRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    paddingTop: 8,
    borderTopWidth: 1,
    marginTop: 4,
  },
  totalLabel: {
    fontSize: 16,
    fontWeight: '700',
  },
  totalValue: {
    fontSize: 18,
    fontWeight: '800',
  },
  guideRow: {
    paddingVertical: 8,
    borderBottomWidth: 1,
  },
  guideTool: {
    fontWeight: '700',
    fontSize: 14,
  },
  guideWhen: {
    fontSize: 13,
    marginTop: 2,
  },
});
