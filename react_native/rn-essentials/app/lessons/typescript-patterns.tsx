import { useState } from 'react';
import { View, Text, Pressable, StyleSheet } from 'react-native';
import { Stack } from 'expo-router';
import { LessonScreen } from '@/components/LessonScreen';
import { Section } from '@/components/Section';
import { DemoBox } from '@/components/DemoBox';
import { useTheme } from '@/context/ThemeContext';
import { InfoBox } from '@/components/InfoBox';

// ── Typed Props ──
interface BadgeProps {
  label: string;
  variant?: 'default' | 'success' | 'warning' | 'error';
  size?: 'sm' | 'md' | 'lg';
}

function Badge({ label, variant = 'default', size = 'md' }: BadgeProps) {
  const { theme } = useTheme();
  const colorMap = {
    default: theme.primary,
    success: theme.success,
    warning: theme.warning,
    error: theme.error,
  };
  const sizeMap = { sm: 11, md: 13, lg: 15 };

  return (
    <View style={[styles.badge, { backgroundColor: colorMap[variant] + '20', borderColor: colorMap[variant] }]}>
      <Text style={{ color: colorMap[variant], fontSize: sizeMap[size], fontWeight: '600' }}>
        {label}
      </Text>
    </View>
  );
}

// ── Generic List Component ──
interface GenericListProps<T> {
  items: T[];
  renderItem: (item: T, index: number) => React.ReactNode;
  keyExtractor: (item: T) => string;
}

function GenericList<T>({ items, renderItem, keyExtractor }: GenericListProps<T>) {
  return (
    <View style={{ gap: 4 }}>
      {items.map((item, i) => (
        <View key={keyExtractor(item)}>{renderItem(item, i)}</View>
      ))}
    </View>
  );
}

// ── Discriminated Union ──
type NotificationType =
  | { kind: 'message'; sender: string; text: string }
  | { kind: 'follow'; follower: string }
  | { kind: 'like'; liker: string; postTitle: string };

function NotificationItem({ notification }: { notification: NotificationType }) {
  const { theme } = useTheme();

  switch (notification.kind) {
    case 'message':
      return (
        <View style={[styles.notifRow, { borderLeftColor: theme.info }]}>
          <Text style={[styles.notifIcon]}>💬</Text>
          <Text style={{ color: theme.text, flex: 1 }}>
            <Text style={{ fontWeight: '700' }}>{notification.sender}</Text> sent: "{notification.text}"
          </Text>
        </View>
      );
    case 'follow':
      return (
        <View style={[styles.notifRow, { borderLeftColor: theme.primary }]}>
          <Text style={styles.notifIcon}>👤</Text>
          <Text style={{ color: theme.text, flex: 1 }}>
            <Text style={{ fontWeight: '700' }}>{notification.follower}</Text> followed you
          </Text>
        </View>
      );
    case 'like':
      return (
        <View style={[styles.notifRow, { borderLeftColor: theme.error }]}>
          <Text style={styles.notifIcon}>❤️</Text>
          <Text style={{ color: theme.text, flex: 1 }}>
            <Text style={{ fontWeight: '700' }}>{notification.liker}</Text> liked "
            {notification.postTitle}"
          </Text>
        </View>
      );
  }
}

// ── Utility Types ──
interface UserProfile {
  id: number;
  name: string;
  email: string;
  avatar: string;
  bio: string;
  createdAt: string;
}

type UserCard = Pick<UserProfile, 'name' | 'avatar' | 'bio'>;
type UserUpdate = Partial<Omit<UserProfile, 'id' | 'createdAt'>>;

export default function TypeScriptPatternsLesson() {
  const { theme } = useTheme();
  const [selectedVariant, setSelectedVariant] = useState<BadgeProps['variant']>('default');

  const notifications: NotificationType[] = [
    { kind: 'message', sender: 'Alice', text: 'Hey! How are you?' },
    { kind: 'follow', follower: 'Bob' },
    { kind: 'like', liker: 'Charlie', postTitle: 'My RN Journey' },
  ];

  const fruits = [
    { name: 'Apple', emoji: '🍎' },
    { name: 'Banana', emoji: '🍌' },
    { name: 'Cherry', emoji: '🍒' },
  ];

  return (
    <>
      <Stack.Screen options={{ title: '12 · TypeScript Patterns' }} />
      <LessonScreen>
        {/* ── Why TypeScript ── */}
        <Section
          title="Why TypeScript in React Native?"
          description="TypeScript catches bugs at compile time that would otherwise crash your app at runtime."
        >
          <InfoBox
            title="TypeScript Benefits in RN"
            items={[
              'Catch undefined/null errors before they crash on a user\'s phone (no browser DevTools to debug!)',
              'Autocomplete for component props, API responses, and navigation params -- massive DX boost',
              'Self-documenting code: interfaces describe exactly what a component expects',
              'Refactor with confidence -- rename a prop and TS shows every place that needs updating',
              'Expo and React Native have first-class TS support -- no extra setup needed',
            ]}
          />

          <InfoBox
            variant="analogy"
            title="Web Analogy"
            items={[
              'If you used PropTypes in React web, TypeScript interfaces replace them entirely -- but at compile time, not runtime',
              'TS interfaces are like a contract: "this component MUST receive these props in these shapes"',
              'Unlike PropTypes, TS errors appear in your editor before you even run the app',
              'If you\'ve used JSDoc @param comments, TS is that but enforced by the compiler',
            ]}
          />
        </Section>

        {/* ── Typed Props ── */}
        <Section
          title="Typed Props"
          description="Define an interface for your component's props. Use optional (?) and union types for variants."
        >
          <DemoBox label="Badge Component with Variants">
            <View style={styles.badgeRow}>
              {(['default', 'success', 'warning', 'error'] as const).map((v) => (
                <Pressable key={v} onPress={() => setSelectedVariant(v)}>
                  <Badge label={v} variant={v} size={selectedVariant === v ? 'lg' : 'sm'} />
                </Pressable>
              ))}
            </View>
            <Text style={[styles.codeBlock, { color: theme.text, backgroundColor: theme.primaryLight, marginTop: 12 }]}>
              {`interface BadgeProps {
  label: string;
  variant?: 'default' | 'success'
           | 'warning' | 'error';
  size?: 'sm' | 'md' | 'lg';
}`}
            </Text>
          </DemoBox>

          <InfoBox
            variant="tip"
            title="Props Patterns"
            items={[
              'Required props: label: string -- component won\'t compile without it',
              'Optional props: size?: "sm" | "md" -- defaults to undefined unless you set a default in destructuring',
              'Union types: variant: "success" | "error" -- only these exact strings are allowed',
              'Use interface for props (extendable) -- type for unions and computed types',
              'Default values: ({ size = "md" }: Props) -- set defaults right in the destructuring',
            ]}
          />
        </Section>

        {/* ── Generics ── */}
        <Section
          title="Generic Components"
          description="Use <T> to make components work with any data type while keeping full type safety."
        >
          <DemoBox label="GenericList<T>">
            <GenericList
              items={fruits}
              keyExtractor={(item) => item.name}
              renderItem={(item) => (
                <View style={[styles.fruitRow, { borderBottomColor: theme.border }]}>
                  <Text style={{ fontSize: 20 }}>{item.emoji}</Text>
                  <Text style={{ color: theme.text, fontSize: 15 }}>{item.name}</Text>
                </View>
              )}
            />
            <Text style={[styles.codeBlock, { color: theme.text, backgroundColor: theme.primaryLight, marginTop: 12 }]}>
              {`interface GenericListProps<T> {
  items: T[];
  renderItem: (item: T, i: number)
    => React.ReactNode;
  keyExtractor: (item: T) => string;
}

function GenericList<T>({
  items, renderItem, keyExtractor
}: GenericListProps<T>) { ... }`}
            </Text>
          </DemoBox>

          <InfoBox
            title="Generics Explained"
            items={[
              '<T> is a placeholder type -- the caller fills it in: GenericList<User> or GenericList<Product>',
              'Like Array<number> vs Array<string> -- same container, different contents, full type safety',
              'The component doesn\'t know what T is, but TypeScript ensures renderItem receives the right type',
              'When you call <GenericList items={users} />, TS infers T = User from the items array type',
              'Use generics when a component works with "any shape of data" but each usage needs type safety',
            ]}
          />

          <InfoBox
            variant="analogy"
            title="Generics = Labeled Boxes"
            items={[
              'A generic is like a shipping box with a label slot -- you write what\'s inside when you use it',
              'GenericList<T> = "a list of... something." GenericList<User> = "a list of users."',
              'The box (component) works the same way regardless of contents, but the label (type) prevents mix-ups',
              'Without generics, you\'d use "any" -- like an unlabeled box where you can\'t tell shoes from books',
            ]}
          />
        </Section>

        {/* ── Discriminated Unions ── */}
        <Section
          title="Discriminated Unions"
          description="A 'kind' field tells TypeScript which shape the object has. switch on it for exhaustive handling."
        >
          <DemoBox label="Notification Types">
            {notifications.map((n, i) => (
              <NotificationItem key={i} notification={n} />
            ))}
            <Text style={[styles.codeBlock, { color: theme.text, backgroundColor: theme.primaryLight, marginTop: 12 }]}>
              {`type Notification =
  | { kind: 'message'; sender: string }
  | { kind: 'follow'; follower: string }
  | { kind: 'like'; liker: string };

// TS narrows the type in each case
switch (n.kind) {
  case 'message': n.sender; // ✓
  case 'follow': n.follower; // ✓
}`}
            </Text>
          </DemoBox>

          <InfoBox
            title="Discriminated Unions Explained"
            items={[
              'A "discriminant" is a shared field (kind, type, status) that tells TS which variant it is',
              'Inside a switch/if on the discriminant, TS automatically narrows the type -- no casting needed',
              'In case "message": TS knows n has sender and text, but NOT follower or liker',
              'If you add a new variant and forget a case, TS can warn you (exhaustive checking)',
              'Perfect for: API responses, notification types, form field types, navigation params',
            ]}
          />

          <InfoBox
            variant="analogy"
            title="Tagged Packages"
            items={[
              'Discriminated unions are like packages with a label: the label tells you what\'s inside',
              'A "message" package contains sender + text. A "follow" package contains follower only',
              'You check the label (kind) first, then you know exactly which fields to expect',
              'In web APIs you see this everywhere: { type: "success", data: ... } vs { type: "error", message: ... }',
            ]}
          />
        </Section>

        {/* ── Utility Types ── */}
        <Section
          title="Utility Types"
          description="TypeScript built-ins: Pick, Omit, Partial, Required, Record — use them to derive types."
        >
          <DemoBox>
            {[
              ['Pick<User, "name" | "avatar">', 'Subset of properties'],
              ['Omit<User, "id" | "createdAt">', 'Everything except listed keys'],
              ['Partial<User>', 'All properties become optional'],
              ['Required<User>', 'All properties become required'],
              ['Record<string, number>', 'Object with string keys, number values'],
              ['ReturnType<typeof fn>', 'Extract return type of a function'],
              ['Parameters<typeof fn>', 'Extract parameter types as tuple'],
            ].map(([type, desc]) => (
              <View key={type} style={[styles.utilRow, { borderBottomColor: theme.border }]}>
                <Text style={[styles.utilType, { color: theme.primary }]}>{type}</Text>
                <Text style={[styles.utilDesc, { color: theme.textSecondary }]}>{desc}</Text>
              </View>
            ))}
          </DemoBox>

          <InfoBox
            variant="tip"
            title="Utility Types in Practice"
            items={[
              'Pick<User, "name" | "avatar"> -- create a UserCard type with only the fields you need for a card UI',
              'Omit<User, "id" | "createdAt"> -- create an UpdateUser type without server-managed fields',
              'Partial<User> -- make all fields optional, perfect for PATCH/update endpoints',
              'Record<string, number> -- type a lookup object like { [key]: count }',
              'These derive types from existing ones -- when User changes, all derived types update automatically',
            ]}
          />
        </Section>

        {/* ── as const ── */}
        <Section
          title="as const & Literal Types"
          description="as const narrows types to their literal values — great for config objects and tuples."
        >
          <DemoBox>
            <Text style={[styles.codeBlock, { color: theme.text, backgroundColor: theme.primaryLight }]}>
              {`// Without as const:
const sizes = ['sm', 'md', 'lg'];
// type: string[]

// With as const:
const sizes = ['sm', 'md', 'lg'] as const;
// type: readonly ['sm', 'md', 'lg']
// sizes[0] is type 'sm', not string

// Extract union type from const array:
type Size = typeof sizes[number];
// → 'sm' | 'md' | 'lg'`}
            </Text>
          </DemoBox>

          <InfoBox
            title="as const Deep Dive"
            items={[
              'Without "as const", TypeScript widens types: const x = "hello" is type string, not "hello"',
              'With "as const", TS treats the value as its literal type: "hello", not string',
              'For arrays: as const makes them readonly tuples with literal element types',
              'typeof sizes[number] extracts a union from a const array -- no need to maintain a separate type',
              'Great for config objects, route names, action types, and theme constants',
            ]}
          />

          <InfoBox
            variant="warning"
            title="Common TypeScript Mistakes in RN"
            items={[
              'Using "any" to silence errors -- you lose all type safety. Use "unknown" and narrow instead',
              'Forgetting to type navigation params -- untyped params are the #1 source of runtime crashes in RN',
              'Over-typing: not every variable needs an explicit type -- let TS infer when the type is obvious',
              'Confusing interface vs type: interfaces extend, types compose with & and | -- use both appropriately',
              'Ignoring strict mode (strict: true in tsconfig) -- without it, TS misses many real bugs',
            ]}
          />
        </Section>
      </LessonScreen>
    </>
  );
}

const styles = StyleSheet.create({
  badge: {
    paddingHorizontal: 10,
    paddingVertical: 4,
    borderRadius: 12,
    borderWidth: 1,
  },
  badgeRow: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
    justifyContent: 'center',
  },
  codeBlock: {
    fontFamily: 'monospace',
    fontSize: 13,
    lineHeight: 20,
    padding: 12,
    borderRadius: 8,
  },
  notifRow: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: 8,
    paddingLeft: 12,
    borderLeftWidth: 3,
    gap: 8,
    marginBottom: 6,
  },
  notifIcon: {
    fontSize: 16,
  },
  fruitRow: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: 8,
    borderBottomWidth: 1,
    gap: 10,
  },
  utilRow: {
    paddingVertical: 8,
    borderBottomWidth: 1,
  },
  utilType: {
    fontFamily: 'monospace',
    fontSize: 13,
    fontWeight: '600',
  },
  utilDesc: {
    fontSize: 13,
    marginTop: 2,
  },
});
