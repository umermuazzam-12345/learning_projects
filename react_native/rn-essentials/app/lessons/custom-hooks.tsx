import { useState } from 'react';
import { View, Text, TextInput, Pressable, ActivityIndicator, StyleSheet } from 'react-native';
import { Stack } from 'expo-router';
import { LessonScreen } from '@/components/LessonScreen';
import { Section } from '@/components/Section';
import { DemoBox } from '@/components/DemoBox';
import { useTheme } from '@/context/ThemeContext';
import { InfoBox } from '@/components/InfoBox';
import { useToggle } from '@/hooks/useToggle';
import { useDebounce } from '@/hooks/useDebounce';
import { useFetch } from '@/hooks/useFetch';
import { useCountdown } from '@/hooks/useCountdown';
import { useForm } from '@/hooks/useForm';

export default function CustomHooksLesson() {
  const { theme } = useTheme();

  // ── useToggle
  const [isOn, toggle] = useToggle(false);
  const [isExpanded, toggleExpanded] = useToggle(false);

  // ── useDebounce
  const [search, setSearch] = useState('');
  const debouncedSearch = useDebounce(search, 500);

  // ── useFetch (reused from networking lesson)
  const { data, loading, error, refetch } = useFetch<{ name: string; id: number }[]>(
    `https://jsonplaceholder.typicode.com/users?_limit=3`
  );

  // ── useCountdown
  const { seconds, isRunning, start, pause, reset, isFinished } = useCountdown(10);

  // ── useForm
  const form = useForm(
    { email: '', message: '' },
    (values) => {
      const errors: Record<string, string> = {};
      if (!values.email.includes('@')) errors.email = 'Invalid email';
      if (values.message.length < 5) errors.message = 'Min 5 chars';
      return errors;
    }
  );

  return (
    <>
      <Stack.Screen options={{ title: '11 · Custom Hooks' }} />
      <LessonScreen>
        {/* ── Why Custom Hooks ── */}
        <Section
          title="Why Custom Hooks?"
          description="Extract reusable stateful logic into functions prefixed with 'use'. They compose like building blocks."
        >
          <InfoBox
            variant="analogy"
            title="Web Analogy"
            items={[
              'Custom hooks are like extracting a utility function -- but for stateful logic that uses React hooks',
              'In vanilla JS, you extract repeated logic into helper functions (formatDate, validateEmail)',
              'Custom hooks do the same, but they can use useState, useEffect, useRef, etc. inside',
              'Think of useFetch as your app\'s reusable "data fetching recipe" -- like axios interceptors but React-native',
              'Every component that calls useFetch gets its own independent copy of the state (loading, data, error)',
            ]}
          />

          <InfoBox
            title="What Makes a Custom Hook?"
            items={[
              'A regular function that starts with "use" and calls other hooks inside',
              'It is NOT a component -- it returns data/functions, not JSX',
              'It can return anything: a value, an array [value, setter], or an object { data, loading }',
              'The "use" prefix is not just convention -- React uses it to enforce the Rules of Hooks',
              'Without "use", React cannot verify that hooks inside are called in the correct order',
            ]}
          />

          <DemoBox>
            <Text style={[styles.codeBlock, { color: theme.text, backgroundColor: theme.primaryLight }]}>
              {`// Rules of Custom Hooks:
// 1. Name MUST start with "use"
// 2. Can call other hooks inside
// 3. Must follow Rules of Hooks
//    (top-level only, not in conditions)
// 4. Each call gets its own state

function useToggle(initial = false) {
  const [value, setValue] = useState(initial);
  const toggle = useCallback(
    () => setValue(v => !v), []
  );
  return [value, toggle, setValue];
}`}
            </Text>
          </DemoBox>

          <InfoBox
            variant="warning"
            title="Rules of Hooks (Apply to Custom Hooks Too!)"
            items={[
              'Must start with "use" -- useToggle, useFetch, useAuth (not getToggle or toggleHook)',
              'Only call hooks at the top level -- never inside if/else, loops, or try/catch',
              'Only call hooks from React functions -- components or other custom hooks, not plain JS functions',
              'Hooks must be called in the SAME ORDER every render -- this is how React tracks state internally',
              'Breaking these rules causes bugs that are extremely hard to debug (state gets "shifted" between hooks)',
            ]}
          />
        </Section>

        {/* ── useToggle Demo ── */}
        <Section
          title="useToggle"
          description="Simple boolean toggle. Replaces the useState + callback pattern you write everywhere."
        >
          <DemoBox label="Two Independent Toggles">
            <Pressable
              onPress={toggle}
              style={[styles.toggleBtn, { backgroundColor: isOn ? theme.success : theme.error }]}
            >
              <Text style={styles.toggleBtnText}>{isOn ? 'ON' : 'OFF'}</Text>
            </Pressable>

            <Pressable onPress={toggleExpanded} style={[styles.expandBtn, { borderColor: theme.primary }]}>
              <Text style={{ color: theme.primary, fontWeight: '600' }}>
                {isExpanded ? 'Collapse ▲' : 'Expand ▼'}
              </Text>
            </Pressable>
            {isExpanded && (
              <View style={[styles.expandContent, { backgroundColor: theme.primaryLight }]}>
                <Text style={{ color: theme.primary }}>
                  This content appears when expanded. Each useToggle call maintains its own state.
                </Text>
              </View>
            )}
          </DemoBox>

          <InfoBox
            variant="tip"
            title="Independent State Per Call"
            items={[
              'Notice both toggles above use the same useToggle hook but have SEPARATE state',
              'isOn and isExpanded don\'t interfere with each other -- each call creates its own useState internally',
              'This is like calling new Map() twice in JS -- you get two independent maps',
              'This is the key insight: hooks are recipes for state, not shared singletons',
            ]}
          />
        </Section>

        {/* ── useDebounce Demo ── */}
        <Section
          title="useDebounce"
          description="Delays a value update by N ms. Essential for search inputs — prevents firing a request on every keystroke."
        >
          <DemoBox label="Debounced Search (500ms)">
            <TextInput
              style={[styles.input, { color: theme.text, borderColor: theme.border, backgroundColor: theme.surface }]}
              placeholder="Type to search..."
              placeholderTextColor={theme.textTertiary}
              value={search}
              onChangeText={setSearch}
            />
            <View style={styles.debounceResult}>
              <View style={styles.debounceRow}>
                <Text style={[styles.debounceLabel, { color: theme.textTertiary }]}>Raw:</Text>
                <Text style={[styles.debounceValue, { color: theme.text }]}>
                  "{search}"
                </Text>
              </View>
              <View style={styles.debounceRow}>
                <Text style={[styles.debounceLabel, { color: theme.textTertiary }]}>Debounced:</Text>
                <Text style={[styles.debounceValue, { color: theme.primary }]}>
                  "{debouncedSearch}"
                </Text>
              </View>
            </View>
          </DemoBox>

          <InfoBox
            variant="analogy"
            title="Hooks Calling Hooks"
            items={[
              'useDebounce uses useState + useEffect internally -- a custom hook composed from built-in hooks',
              'This is hook composition: your hooks can call other hooks, which can call other hooks',
              'Like function composition in JS: pipe(validate, transform, format) -- each layer adds behavior',
              'useFetch might use useDebounce inside it to debounce rapid refetches -- hooks composing hooks',
            ]}
          />
        </Section>

        {/* ── useFetch Demo ── */}
        <Section
          title="useFetch"
          description="Encapsulates fetch, loading, error, and abort logic. Returns data + refetch."
        >
          <DemoBox label="Auto-fetched Users">
            {loading && <ActivityIndicator color={theme.primary} />}
            {error && <Text style={{ color: theme.error }}>Error: {error}</Text>}
            {data?.map((user) => (
              <Text key={user.id} style={[styles.fetchItem, { color: theme.text, borderBottomColor: theme.border }]}>
                {user.id}. {user.name}
              </Text>
            ))}
            <Pressable onPress={refetch} style={[styles.refetchBtn, { borderColor: theme.primary }]}>
              <Text style={{ color: theme.primary, fontWeight: '600' }}>Refetch</Text>
            </Pressable>
          </DemoBox>

          <InfoBox
            variant="tip"
            title="When to Extract a Custom Hook"
            items={[
              'You find yourself copy-pasting the same useState + useEffect pattern in 2+ components',
              'A component is getting bloated with logic that is not about rendering',
              'You want to test stateful logic independently from the UI',
              'The pattern is generic enough to be reusable (fetching, form state, toggle, timer)',
              'Rule of thumb: if you can name the pattern (useAuth, useForm, useDebounce), it\'s a hook',
            ]}
          />
        </Section>

        {/* ── useCountdown Demo ── */}
        <Section
          title="useCountdown"
          description="A countdown timer with start, pause, and reset. Demonstrates interval cleanup and derived state."
        >
          <DemoBox>
            <Text style={[styles.countdownValue, { color: isFinished ? theme.success : theme.text }]}>
              {isFinished ? 'Done!' : `${seconds}s`}
            </Text>
            <View style={styles.countdownActions}>
              <Pressable
                onPress={isRunning ? pause : start}
                disabled={isFinished}
                style={[styles.countdownBtn, { backgroundColor: isRunning ? theme.warning : theme.primary, opacity: isFinished ? 0.5 : 1 }]}
              >
                <Text style={styles.countdownBtnText}>{isRunning ? 'Pause' : 'Start'}</Text>
              </Pressable>
              <Pressable onPress={reset} style={[styles.countdownBtn, { backgroundColor: theme.textTertiary }]}>
                <Text style={styles.countdownBtnText}>Reset</Text>
              </Pressable>
            </View>
          </DemoBox>
        </Section>

        {/* ── useForm Demo ── */}
        <Section
          title="useForm"
          description="Generic form handler with validation, touched tracking, and submit. Replaces verbose form boilerplate."
        >
          <DemoBox label="Contact Form">
            <TextInput
              style={[styles.input, {
                color: theme.text,
                borderColor: form.touched.email && form.errors.email ? theme.error : theme.border,
                backgroundColor: theme.surface,
              }]}
              placeholder="Email"
              placeholderTextColor={theme.textTertiary}
              value={form.values.email}
              onChangeText={(t) => form.setValue('email', t)}
              onBlur={() => form.setFieldTouched('email')}
              keyboardType="email-address"
            />
            {form.touched.email && form.errors.email && (
              <Text style={{ color: theme.error, fontSize: 12, marginTop: 2 }}>{form.errors.email}</Text>
            )}

            <TextInput
              style={[styles.input, {
                color: theme.text,
                borderColor: form.touched.message && form.errors.message ? theme.error : theme.border,
                backgroundColor: theme.surface,
                marginTop: 8,
              }]}
              placeholder="Message (min 5 chars)"
              placeholderTextColor={theme.textTertiary}
              value={form.values.message}
              onChangeText={(t) => form.setValue('message', t)}
              onBlur={() => form.setFieldTouched('message')}
            />
            {form.touched.message && form.errors.message && (
              <Text style={{ color: theme.error, fontSize: 12, marginTop: 2 }}>{form.errors.message}</Text>
            )}

            <View style={styles.formActions}>
              <Pressable
                onPress={() => form.handleSubmit(() => {})}
                style={[styles.submitBtn, { backgroundColor: theme.primary }]}
              >
                <Text style={{ color: '#FFF', fontWeight: '600' }}>Validate</Text>
              </Pressable>
              <Pressable onPress={form.reset} style={[styles.resetBtn, { borderColor: theme.border }]}>
                <Text style={{ color: theme.textSecondary, fontWeight: '600' }}>Reset</Text>
              </Pressable>
            </View>
          </DemoBox>

          <InfoBox
            title="The Custom Hook Mindset"
            items={[
              'Start by writing the logic inline in a component -- don\'t extract prematurely',
              'When you see the same pattern in a second component, extract it into a hook',
              'Name it after what it DOES, not how: useAuth (good) vs useStateAndEffect (bad)',
              'Return the minimal API the consumer needs -- hide implementation details',
              'Custom hooks are the React way to share logic -- prefer them over HOCs and render props',
            ]}
          />

          <InfoBox
            variant="tip"
            title="Testing Custom Hooks"
            items={[
              'Use @testing-library/react-hooks (or renderHook from @testing-library/react-native)',
              'Test the hook in isolation -- no component needed: const { result } = renderHook(() => useToggle())',
              'Assert on result.current -- the hook\'s return value',
              'Use act() to wrap state updates: act(() => result.current[1]()) to toggle',
              'This is a major advantage of custom hooks -- the logic is testable without rendering any UI',
            ]}
          />
        </Section>
      </LessonScreen>
    </>
  );
}

const styles = StyleSheet.create({
  codeBlock: {
    fontFamily: 'monospace',
    fontSize: 13,
    lineHeight: 20,
    padding: 12,
    borderRadius: 8,
  },
  toggleBtn: {
    paddingVertical: 14,
    borderRadius: 10,
    alignItems: 'center',
  },
  toggleBtnText: {
    color: '#FFF',
    fontWeight: '700',
    fontSize: 18,
  },
  expandBtn: {
    paddingVertical: 10,
    borderRadius: 8,
    borderWidth: 1,
    alignItems: 'center',
    marginTop: 8,
  },
  expandContent: {
    padding: 12,
    borderRadius: 8,
    marginTop: 4,
  },
  input: {
    borderWidth: 1,
    borderRadius: 8,
    paddingHorizontal: 12,
    paddingVertical: 10,
    fontSize: 14,
  },
  debounceResult: {
    marginTop: 12,
    gap: 6,
  },
  debounceRow: {
    flexDirection: 'row',
    gap: 8,
    alignItems: 'center',
  },
  debounceLabel: {
    fontSize: 13,
    fontWeight: '600',
    width: 80,
  },
  debounceValue: {
    fontFamily: 'monospace',
    fontSize: 14,
    flex: 1,
  },
  fetchItem: {
    paddingVertical: 8,
    borderBottomWidth: 1,
    fontSize: 14,
  },
  refetchBtn: {
    paddingVertical: 10,
    borderRadius: 8,
    borderWidth: 1,
    alignItems: 'center',
    marginTop: 8,
  },
  countdownValue: {
    fontSize: 56,
    fontWeight: '800',
    textAlign: 'center',
  },
  countdownActions: {
    flexDirection: 'row',
    gap: 12,
    justifyContent: 'center',
    marginTop: 12,
  },
  countdownBtn: {
    paddingVertical: 10,
    paddingHorizontal: 24,
    borderRadius: 10,
  },
  countdownBtnText: {
    color: '#FFF',
    fontWeight: '700',
  },
  formActions: {
    flexDirection: 'row',
    gap: 12,
    marginTop: 12,
  },
  submitBtn: {
    flex: 2,
    paddingVertical: 12,
    borderRadius: 8,
    alignItems: 'center',
  },
  resetBtn: {
    flex: 1,
    paddingVertical: 12,
    borderRadius: 8,
    alignItems: 'center',
    borderWidth: 1,
  },
});
