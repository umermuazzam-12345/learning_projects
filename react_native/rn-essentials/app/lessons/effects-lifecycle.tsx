import { useState, useEffect, useRef, useCallback } from 'react';
import { View, Text, Pressable, AppState, StyleSheet } from 'react-native';
import { Stack, useFocusEffect } from 'expo-router';
import { LessonScreen } from '@/components/LessonScreen';
import { Section } from '@/components/Section';
import { DemoBox } from '@/components/DemoBox';
import { InfoBox } from '@/components/InfoBox';
import { useTheme } from '@/context/ThemeContext';

export default function EffectsLifecycleLesson() {
  const { theme } = useTheme();

  // ── Mount/Unmount tracking
  const [showChild, setShowChild] = useState(true);

  // ── Timer with cleanup
  const [seconds, setSeconds] = useState(0);
  const [timerActive, setTimerActive] = useState(false);

  useEffect(() => {
    if (!timerActive) return;
    const id = setInterval(() => setSeconds((s) => s + 1), 1000);
    return () => clearInterval(id);
  }, [timerActive]);

  // ── Dependency tracking
  const [depA, setDepA] = useState(0);
  const [depB, setDepB] = useState(0);
  const [effectLog, setEffectLog] = useState<string[]>([]);

  useEffect(() => {
    setEffectLog((prev) => [...prev.slice(-4), `Effect ran: depA=${depA}`]);
  }, [depA]);

  // ── AppState
  const [appState, setAppState] = useState(AppState.currentState);
  const [appStateLog, setAppStateLog] = useState<string[]>([AppState.currentState]);

  useEffect(() => {
    const sub = AppState.addEventListener('change', (next) => {
      setAppState(next);
      setAppStateLog((prev) => [...prev.slice(-4), next]);
    });
    return () => sub.remove();
  }, []);

  // ── useFocusEffect
  const [focusCount, setFocusCount] = useState(0);

  useFocusEffect(
    useCallback(() => {
      setFocusCount((c) => c + 1);
      return () => {};
    }, [])
  );

  return (
    <>
      <Stack.Screen options={{ title: '07 · Effects & Lifecycle' }} />
      <LessonScreen>
        {/* ── useEffect Basics ── */}
        <Section
          title="useEffect Basics"
          description="Runs after render. The dependency array controls WHEN it re-runs. Return a cleanup function."
        >
          <DemoBox label="Three Forms of useEffect">
            <Text style={[styles.codeBlock, { color: theme.text, backgroundColor: theme.primaryLight }]}>
              {`// 1. Run on EVERY render (no dep array)
useEffect(() => { ... });

// 2. Run ONCE on mount (empty array)
useEffect(() => { ... }, []);

// 3. Run when deps change
useEffect(() => { ... }, [dep1, dep2]);

// Cleanup runs before next effect & on unmount
useEffect(() => {
  const sub = subscribe();
  return () => sub.unsubscribe();
}, []);`}
            </Text>
          </DemoBox>
          <InfoBox
            title="What useEffect Really Is"
            items={[
              'useEffect is NOT a lifecycle method -- it\'s a synchronization tool',
              'Think of it as: "sync my component with something external"',
              'External things: API calls, timers, subscriptions, DOM/native events, localStorage',
              'React handles rendering -- useEffect handles everything OUTSIDE React',
            ]}
          />
          <InfoBox
            variant="analogy"
            title="Web Analogy"
            items={[
              'useEffect with [] = window.addEventListener("load", ...) -- runs once',
              'useEffect with [dep] = MutationObserver watching specific values',
              'useEffect without deps = code that re-runs after every DOM update',
              'The cleanup return = removeEventListener -- always clean up what you set up',
            ]}
          />
        </Section>

        {/* ── Cleanup Demo ── */}
        <Section
          title="Effect Cleanup"
          description="The cleanup function prevents memory leaks — intervals, subscriptions, and listeners must be cleaned up."
        >
          <DemoBox label="Timer with Cleanup">
            <Text style={[styles.timerValue, { color: theme.text }]}>{seconds}s</Text>
            <View style={styles.timerActions}>
              <Pressable
                onPress={() => setTimerActive(!timerActive)}
                style={[styles.timerBtn, { backgroundColor: timerActive ? theme.error : theme.success }]}
              >
                <Text style={styles.timerBtnText}>{timerActive ? 'Stop' : 'Start'}</Text>
              </Pressable>
              <Pressable
                onPress={() => { setTimerActive(false); setSeconds(0); }}
                style={[styles.timerBtn, { backgroundColor: theme.textTertiary }]}
              >
                <Text style={styles.timerBtnText}>Reset</Text>
              </Pressable>
            </View>
            <Text style={[styles.hint, { color: theme.textTertiary }]}>
              The interval is cleaned up when you stop (clearInterval in return fn)
            </Text>
          </DemoBox>
          <InfoBox
            variant="warning"
            title="Why Cleanup Matters"
            items={[
              'Without cleanup, the interval keeps running even after the component unmounts',
              'This causes "setState on unmounted component" warnings and memory leaks',
              'Cleanup runs in TWO situations: before the next effect call AND on unmount',
              'Rule: if you set something up (subscribe, interval, listener), always tear it down',
            ]}
          />
          <InfoBox
            variant="tip"
            title="Async in useEffect"
            items={[
              'You CANNOT make the effect callback itself async: useEffect(async () => ...) is wrong',
              'useEffect expects a cleanup function return, not a Promise',
              'Instead, define an async function inside and call it: const fetchData = async () => { ... }; fetchData();',
              'Or use an IIFE: useEffect(() => { (async () => { ... })(); }, []);',
            ]}
          />
        </Section>

        {/* ── Dependency Array ── */}
        <Section
          title="Dependency Array"
          description="Effect only re-runs when listed dependencies change. depB is NOT listed, so changing it won't trigger the effect."
        >
          <DemoBox label="Tracked vs Untracked">
            <View style={styles.depRow}>
              <View style={styles.depCol}>
                <Text style={[styles.depLabel, { color: theme.primary }]}>
                  depA (tracked): {depA}
                </Text>
                <Pressable
                  onPress={() => setDepA((d) => d + 1)}
                  style={[styles.depBtn, { backgroundColor: theme.primary }]}
                >
                  <Text style={styles.depBtnText}>Increment A</Text>
                </Pressable>
              </View>
              <View style={styles.depCol}>
                <Text style={[styles.depLabel, { color: theme.secondary }]}>
                  depB (untracked): {depB}
                </Text>
                <Pressable
                  onPress={() => setDepB((d) => d + 1)}
                  style={[styles.depBtn, { backgroundColor: theme.secondary }]}
                >
                  <Text style={styles.depBtnText}>Increment B</Text>
                </Pressable>
              </View>
            </View>
            <View style={[styles.logBox, { backgroundColor: theme.primaryLight }]}>
              <Text style={[styles.logTitle, { color: theme.textTertiary }]}>Effect Log:</Text>
              {effectLog.map((log, i) => (
                <Text key={i} style={[styles.logEntry, { color: theme.text }]}>
                  {log}
                </Text>
              ))}
            </View>
          </DemoBox>
          <InfoBox
            title="Dependency Array Rules"
            items={[
              'List every variable from the component scope that the effect reads',
              'If you use depA inside the effect, it MUST be in the array',
              'Omitting a dependency doesn\'t skip the effect -- it makes it stale (reads old values)',
              'The ESLint rule react-hooks/exhaustive-deps catches missing deps automatically',
            ]}
          />
          <InfoBox
            variant="warning"
            title="Common Dependency Mistakes"
            items={[
              'Objects and arrays as deps: {} !== {} even with same contents -- effect runs every render',
              'Fix: use useMemo for objects, or depend on primitive values like obj.id instead',
              'Functions as deps: every render creates a new function reference',
              'Fix: wrap the function in useCallback, or move it inside the effect',
            ]}
          />
        </Section>

        {/* ── Mount/Unmount ── */}
        <Section
          title="Mount & Unmount"
          description="Components mount when rendered and unmount when removed from the tree."
        >
          <DemoBox label="Toggle Child Component">
            <Pressable
              onPress={() => setShowChild(!showChild)}
              style={[styles.toggleBtn, { backgroundColor: theme.primary }]}
            >
              <Text style={styles.toggleBtnText}>
                {showChild ? 'Unmount Child' : 'Mount Child'}
              </Text>
            </Pressable>
            {showChild && <MountTracker />}
          </DemoBox>
          <InfoBox
            variant="analogy"
            title="Mount/Unmount = DOM Insert/Remove"
            items={[
              'Mounting = document.body.appendChild(element) -- the component appears in the tree',
              'Unmounting = element.remove() -- React removes it from the tree entirely',
              'useEffect cleanup on unmount = removing event listeners when an element is deleted',
              'Toggle the child above to see: mount triggers the effect, unmount triggers cleanup',
            ]}
          />
        </Section>

        {/* ── AppState ── */}
        <Section
          title="AppState"
          description="Detect when the app goes to background/foreground. Great for pausing/resuming, analytics, or refresh."
        >
          <DemoBox label={`Current: ${appState}`}>
            <Text style={[styles.hint, { color: theme.textSecondary }]}>
              Minimize the app and come back to see state changes
            </Text>
            <View style={[styles.logBox, { backgroundColor: theme.primaryLight }]}>
              {appStateLog.map((state, i) => (
                <Text key={i} style={[styles.logEntry, { color: theme.text }]}>
                  {state}
                </Text>
              ))}
            </View>
          </DemoBox>
          <InfoBox
            variant="tip"
            title="Common AppState Patterns"
            items={[
              'Pause/resume: stop a timer or animation when the app goes to background',
              'Refresh data: re-fetch when the user comes back to the foreground',
              'Analytics: track time spent in-app vs. backgrounded',
              'No web equivalent -- browsers have document.visibilityState but apps background differently',
            ]}
          />
        </Section>

        {/* ── useFocusEffect ── */}
        <Section
          title="useFocusEffect"
          description="From expo-router — runs when the screen gains focus, re-runs each time you navigate back."
        >
          <DemoBox>
            <Text style={[styles.focusValue, { color: theme.primary }]}>
              Screen focused {focusCount} time{focusCount !== 1 ? 's' : ''}
            </Text>
            <Text style={[styles.hint, { color: theme.textTertiary }]}>
              Navigate away and back to see this increment
            </Text>
          </DemoBox>
          <InfoBox
            title="useFocusEffect vs useEffect"
            items={[
              'useEffect([]) runs once when the component MOUNTS -- and screens stay mounted in a stack',
              'useFocusEffect runs every time the screen comes into FOCUS (navigated to or returned to)',
              'Use useFocusEffect for: refreshing data, resetting forms, starting animations on screen entry',
              'Always wrap the callback in useCallback to prevent re-running on every render',
            ]}
          />
          <InfoBox
            variant="analogy"
            title="Web Equivalent"
            items={[
              'On the web, navigating away unmounts the page -- going back re-mounts and re-fetches',
              'In React Native, screens in a stack stay mounted in memory for instant back-navigation',
              'useFocusEffect bridges this gap -- it gives you the "page load" behavior you expect from web',
              'Think of it as window.addEventListener("focus") but for individual screens',
            ]}
          />
        </Section>
      </LessonScreen>
    </>
  );
}

function MountTracker() {
  const { theme } = useTheme();
  const [status, setStatus] = useState('Mounting...');

  useEffect(() => {
    setStatus('Mounted!');
    return () => {
      // cleanup runs on unmount
    };
  }, []);

  return (
    <View style={[styles.childBox, { backgroundColor: theme.primaryLight, borderColor: theme.primary }]}>
      <Text style={{ color: theme.primary, fontWeight: '600' }}>{status}</Text>
    </View>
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
  timerValue: {
    fontSize: 48,
    fontWeight: '800',
    textAlign: 'center',
  },
  timerActions: {
    flexDirection: 'row',
    gap: 12,
    justifyContent: 'center',
    marginTop: 12,
  },
  timerBtn: {
    paddingVertical: 10,
    paddingHorizontal: 24,
    borderRadius: 10,
  },
  timerBtnText: {
    color: '#FFF',
    fontWeight: '700',
  },
  hint: {
    fontSize: 13,
    textAlign: 'center',
    marginTop: 8,
  },
  depRow: {
    flexDirection: 'row',
    gap: 12,
  },
  depCol: {
    flex: 1,
    alignItems: 'center',
    gap: 8,
  },
  depLabel: {
    fontSize: 13,
    fontWeight: '600',
    textAlign: 'center',
  },
  depBtn: {
    paddingVertical: 8,
    paddingHorizontal: 16,
    borderRadius: 8,
  },
  depBtnText: {
    color: '#FFF',
    fontWeight: '600',
    fontSize: 13,
  },
  logBox: {
    padding: 10,
    borderRadius: 8,
    marginTop: 12,
    gap: 2,
  },
  logTitle: {
    fontSize: 11,
    fontWeight: '600',
    textTransform: 'uppercase',
    marginBottom: 4,
  },
  logEntry: {
    fontFamily: 'monospace',
    fontSize: 13,
  },
  toggleBtn: {
    paddingVertical: 12,
    borderRadius: 10,
    alignItems: 'center',
  },
  toggleBtnText: {
    color: '#FFF',
    fontWeight: '600',
  },
  childBox: {
    padding: 16,
    borderRadius: 8,
    borderWidth: 1,
    alignItems: 'center',
    marginTop: 8,
  },
  focusValue: {
    fontSize: 18,
    fontWeight: '700',
    textAlign: 'center',
  },
});
