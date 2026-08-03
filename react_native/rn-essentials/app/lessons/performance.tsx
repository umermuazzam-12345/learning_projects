import { useState, useCallback, useMemo, memo } from 'react';
import { View, Text, Pressable, FlatList, StyleSheet } from 'react-native';
import { Stack } from 'expo-router';
import { LessonScreen } from '@/components/LessonScreen';
import { Section } from '@/components/Section';
import { DemoBox } from '@/components/DemoBox';
import { InfoBox } from '@/components/InfoBox';
import { useTheme } from '@/context/ThemeContext';

// ── Heavy computation
function fibonacci(n: number): number {
  if (n <= 1) return n;
  return fibonacci(n - 1) + fibonacci(n - 2);
}

// Module-level render counters
const renderCounts: Record<string, number> = {};

// ── Unoptimized child
function ExpensiveChild({ value, label }: { value: number; label: string }) {
  const { theme } = useTheme();
  renderCounts[label] = (renderCounts[label] ?? 0) + 1;

  return (
    <View style={[styles.childBox, { borderColor: theme.warning }]}>
      <Text style={{ color: theme.text, fontWeight: '600' }}>{label}: {value}</Text>
      <Text style={{ color: theme.warning, fontSize: 12 }}>Renders: {renderCounts[label]}</Text>
    </View>
  );
}

// ── Memoized child
const MemoizedChild = memo(function MemoizedChild({
  value,
  label,
}: {
  value: number;
  label: string;
}) {
  const { theme } = useTheme();
  renderCounts[label] = (renderCounts[label] ?? 0) + 1;

  return (
    <View style={[styles.childBox, { borderColor: theme.success }]}>
      <Text style={{ color: theme.text, fontWeight: '600' }}>{label}: {value}</Text>
      <Text style={{ color: theme.success, fontSize: 12 }}>Renders: {renderCounts[label]}</Text>
    </View>
  );
});

// ── FlatList item
interface ListItem {
  id: string;
  title: string;
  subtitle: string;
}

const LARGE_LIST: ListItem[] = Array.from({ length: 500 }, (_, i) => ({
  id: String(i),
  title: `Item ${i + 1}`,
  subtitle: `Description for item ${i + 1}`,
}));

const ITEM_HEIGHT = 60;

export default function PerformanceLesson() {
  const { theme } = useTheme();
  const [count, setCount] = useState(0);
  const [fibInput, setFibInput] = useState(35);
  const [unrelatedState, setUnrelatedState] = useState(0);

  // ── useMemo: cache expensive computation
  const fibResult = useMemo(() => fibonacci(fibInput), [fibInput]);

  // ── useCallback: stable function reference
  const handlePress = useCallback(() => {
    setCount((c) => c + 1);
  }, []);

  // ── FlatList getItemLayout
  const getItemLayout = useCallback(
    (_: unknown, index: number) => ({
      length: ITEM_HEIGHT,
      offset: ITEM_HEIGHT * index,
      index,
    }),
    []
  );

  const renderListItem = useCallback(
    ({ item }: { item: ListItem }) => (
      <View style={[styles.listItem, { borderBottomColor: theme.border }]}>
        <Text style={[styles.listTitle, { color: theme.text }]}>{item.title}</Text>
        <Text style={[styles.listSubtitle, { color: theme.textSecondary }]}>{item.subtitle}</Text>
      </View>
    ),
    [theme]
  );

  return (
    <>
      <Stack.Screen options={{ title: '13 · Performance' }} />
      <LessonScreen>
        {/* ── React.memo ── */}
        <Section
          title="React.memo"
          description="Wrapping a component in memo() skips re-render if props haven't changed. Compare the render counts."
        >
          <DemoBox label="Parent re-renders → child behavior">
            <Pressable
              onPress={() => setUnrelatedState((s) => s + 1)}
              style={[styles.btn, { backgroundColor: theme.primary }]}
            >
              <Text style={styles.btnText}>
                Re-render Parent (state: {unrelatedState})
              </Text>
            </Pressable>
            <View style={styles.childRow}>
              <ExpensiveChild value={42} label="No memo" />
              <MemoizedChild value={42} label="With memo" />
            </View>
            <Text style={[styles.hint, { color: theme.textTertiary }]}>
              The unmemoized child re-renders every time. The memoized one stays at 1.
            </Text>
          </DemoBox>
          <InfoBox
            title="Understanding Re-renders"
            items={[
              'When state changes, React re-renders that component AND all its children -- this is normal and usually fast',
              'React.memo() wraps a component so it skips re-rendering when props have not changed (shallow comparison)',
              'Shallow comparison means: primitives compared by value, objects/arrays compared by reference',
              'In the demo above, ExpensiveChild re-renders every time the parent does, even though value={42} never changes',
            ]}
          />
          <InfoBox
            variant="analogy"
            title="Web Analogy"
            items={[
              'React.memo is like React.PureComponent from class components -- it does a shallow props check before re-rendering',
              'Think of it as the component asking: "Did anything I care about actually change? No? Then I will skip the work."',
            ]}
          />
        </Section>

        {/* ── useMemo ── */}
        <Section
          title="useMemo"
          description="Cache the result of an expensive computation. Only re-runs when dependencies change."
        >
          <DemoBox label={`fibonacci(${fibInput}) = ${fibResult}`}>
            <View style={styles.fibRow}>
              {[10, 20, 30, 35].map((n) => (
                <Pressable
                  key={n}
                  onPress={() => setFibInput(n)}
                  style={[
                    styles.fibBtn,
                    { backgroundColor: fibInput === n ? theme.primary : theme.primaryLight },
                  ]}
                >
                  <Text
                    style={{ color: fibInput === n ? '#FFF' : theme.primary, fontWeight: '600' }}
                  >
                    fib({n})
                  </Text>
                </Pressable>
              ))}
            </View>
            <Text style={[styles.hint, { color: theme.textTertiary }]}>
              Without useMemo, fibonacci would recalculate on every render — even from unrelated
              state changes
            </Text>
          </DemoBox>
          <InfoBox
            title="How useMemo Works"
            items={[
              'useMemo(() => expensiveWork(input), [input]) -- runs the function only when input changes',
              'On re-renders where dependencies have not changed, it returns the cached result instantly',
              'Without useMemo, fibonacci(35) would recalculate on EVERY render -- even from unrelated state updates',
              'Think of it as a computed property with dependency tracking',
            ]}
          />
          <InfoBox
            variant="warning"
            title="When NOT to Use useMemo"
            items={[
              'Simple calculations (adding numbers, string concatenation) -- useMemo has its own overhead',
              'Values that change every render anyway -- the cache never hits',
              'Inside components that rarely re-render -- no performance problem to solve',
            ]}
          />
        </Section>

        {/* ── useCallback ── */}
        <Section
          title="useCallback"
          description="Returns a stable function reference. Without it, a new function is created every render, breaking memo."
        >
          <DemoBox>
            <Pressable onPress={handlePress} style={[styles.btn, { backgroundColor: theme.primary }]}>
              <Text style={styles.btnText}>Count: {count}</Text>
            </Pressable>
            <Text style={[styles.codeBlock, { color: theme.text, backgroundColor: theme.primaryLight, marginTop: 12 }]}>
              {`// Without useCallback:
// new function every render →
// memo'd child re-renders anyway
<Child onPress={() => setCount(c+1)} />

// With useCallback:
// same reference → memo works
const handlePress = useCallback(() => {
  setCount(c => c + 1);
}, []);
<Child onPress={handlePress} />`}
            </Text>
          </DemoBox>
          <InfoBox
            title="Why useCallback Matters"
            items={[
              'In JavaScript, () => {} !== () => {} -- each render creates a brand new function object',
              'If you pass a new function to a memo\'d child, memo sees "new prop" and re-renders anyway',
              'useCallback returns the SAME function reference across renders (as long as deps do not change)',
              'useCallback + React.memo = the combo that actually prevents unnecessary child re-renders',
            ]}
          />
          <InfoBox
            variant="analogy"
            title="Web Analogy"
            items={[
              'Imagine assigning a click handler in a React web app: onClick={() => doStuff()} creates a new function every render',
              'useCallback is like storing that handler in a ref -- same identity each time, so PureComponent / memo sees no change',
            ]}
          />
        </Section>

        {/* ── FlatList Optimization ── */}
        <Section
          title="FlatList Optimization"
          description="Key props for performant lists with hundreds of items."
        >
          <DemoBox label={`500-item list with getItemLayout`}>
            <FlatList
              data={LARGE_LIST}
              renderItem={renderListItem}
              keyExtractor={(item) => item.id}
              getItemLayout={getItemLayout}
              initialNumToRender={10}
              maxToRenderPerBatch={10}
              windowSize={5}
              style={styles.flatList}
            />
          </DemoBox>
          <DemoBox>
            {[
              ['getItemLayout', 'Skip measurement for fixed-height items — huge perf win'],
              ['initialNumToRender', 'Render fewer items initially (default 10)'],
              ['maxToRenderPerBatch', 'Items per render batch during scroll'],
              ['windowSize', 'Multiplier of viewport to keep rendered (default 21)'],
              ['removeClippedSubviews', 'Detach off-screen views (Android mainly)'],
              ['keyExtractor', 'Stable keys prevent unnecessary re-mounts'],
            ].map(([prop, desc]) => (
              <View key={prop} style={[styles.propRow, { borderBottomColor: theme.border }]}>
                <Text style={[styles.propName, { color: theme.primary }]}>{prop}</Text>
                <Text style={[styles.propDesc, { color: theme.textSecondary }]}>{desc}</Text>
              </View>
            ))}
          </DemoBox>
          <InfoBox
            title="FlatList vs ScrollView"
            items={[
              'ScrollView renders ALL items at once -- fine for short lists, but crashes with 1000+ items',
              'FlatList virtualizes: only renders items visible on screen plus a small buffer window',
              'getItemLayout is the biggest single performance win -- it lets FlatList skip measuring each item',
              'windowSize=5 means render 5 viewports of items total (2 above, current, 2 below)',
            ]}
          />
          <InfoBox
            variant="analogy"
            title="Web Analogy"
            items={[
              'FlatList is like react-window or react-virtualized from the web -- same virtual scrolling concept',
              'getItemLayout is like telling the virtualizer the row height upfront so it can calculate scroll positions without rendering',
            ]}
          />
        </Section>

        {/* ── Rules of Thumb ── */}
        <Section title="Performance Rules">
          <DemoBox>
            <Text style={{ color: theme.textSecondary, lineHeight: 22 }}>
              1. Don't optimize prematurely — measure first{'\n'}
              2. memo() for components that receive the same props often{'\n'}
              3. useMemo for expensive computations only{'\n'}
              4. useCallback when passing functions to memo'd children{'\n'}
              5. Avoid inline objects/arrays as props (new ref each render){'\n'}
              6. Use getItemLayout for fixed-height FlatList items{'\n'}
              7. Move static data outside the component{'\n'}
              8. Use React DevTools Profiler to find bottlenecks
            </Text>
          </DemoBox>
          <InfoBox
            variant="warning"
            title="The Golden Rule: Measure First, Optimize Second"
            items={[
              'Premature optimization is the root of all evil -- most React re-renders cost less than 1ms',
              'ALWAYS measure first with React DevTools Profiler or the why-did-you-render library',
              'Wrapping everything in memo/useMemo/useCallback hurts readability and adds memory overhead',
              'Optimize only when you can prove a real, user-visible performance problem exists',
            ]}
          />
          <InfoBox
            variant="tip"
            title="Quick Optimization Checklist"
            items={[
              'List items re-rendering on every scroll? -> memo the item component + useCallback for handlers',
              'A computation is visibly slow? -> useMemo with correct dependencies',
              'Child re-rendering when parent state changes? -> React.memo + check if you pass stable props',
              'Images flickering on scroll? -> Use react-native-fast-image or proper cache headers',
            ]}
          />
        </Section>
      </LessonScreen>
    </>
  );
}

const styles = StyleSheet.create({
  btn: {
    paddingVertical: 14,
    borderRadius: 10,
    alignItems: 'center',
  },
  btnText: {
    color: '#FFF',
    fontWeight: '600',
    fontSize: 15,
  },
  childRow: {
    flexDirection: 'row',
    gap: 12,
    marginTop: 12,
  },
  childBox: {
    flex: 1,
    padding: 12,
    borderRadius: 8,
    borderWidth: 2,
    alignItems: 'center',
    gap: 4,
  },
  hint: {
    fontSize: 12,
    textAlign: 'center',
    marginTop: 8,
  },
  fibRow: {
    flexDirection: 'row',
    gap: 8,
  },
  fibBtn: {
    flex: 1,
    paddingVertical: 10,
    borderRadius: 8,
    alignItems: 'center',
  },
  codeBlock: {
    fontFamily: 'monospace',
    fontSize: 13,
    lineHeight: 20,
    padding: 12,
    borderRadius: 8,
  },
  flatList: {
    height: 200,
  },
  listItem: {
    height: ITEM_HEIGHT,
    justifyContent: 'center',
    paddingHorizontal: 12,
    borderBottomWidth: 1,
  },
  listTitle: {
    fontSize: 15,
    fontWeight: '600',
  },
  listSubtitle: {
    fontSize: 13,
    marginTop: 2,
  },
  propRow: {
    paddingVertical: 8,
    borderBottomWidth: 1,
  },
  propName: {
    fontFamily: 'monospace',
    fontWeight: '700',
    fontSize: 13,
  },
  propDesc: {
    fontSize: 13,
    marginTop: 2,
  },
});
