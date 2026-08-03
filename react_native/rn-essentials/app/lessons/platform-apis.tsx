import { View, Text, Platform, useWindowDimensions, StatusBar, StyleSheet } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { Stack } from 'expo-router';
import { LessonScreen } from '@/components/LessonScreen';
import { Section } from '@/components/Section';
import { DemoBox } from '@/components/DemoBox';
import { InfoBox } from '@/components/InfoBox';
import { useTheme } from '@/context/ThemeContext';

export default function PlatformApisLesson() {
  const { theme } = useTheme();
  const { width, height } = useWindowDimensions();
  const insets = useSafeAreaInsets();

  return (
    <>
      <Stack.Screen options={{ title: '14 · Platform APIs' }} />
      <LessonScreen>
        {/* ── Platform.OS ── */}
        <Section
          title="Platform.OS"
          description="Detect the current platform. Returns 'ios', 'android', or 'web'."
        >
          <DemoBox label={`Running on: ${Platform.OS}`}>
            <View style={[styles.platformBadge, { backgroundColor: Platform.OS === 'ios' ? '#007AFF' : Platform.OS === 'android' ? '#3DDC84' : theme.primary }]}>
              <Text style={styles.platformBadgeText}>
                {Platform.OS === 'ios' ? '🍎 iOS' : Platform.OS === 'android' ? '🤖 Android' : '🌐 Web'}
              </Text>
            </View>
            <Text style={[styles.codeBlock, { color: theme.text, backgroundColor: theme.primaryLight, marginTop: 12 }]}>
              {`import { Platform } from 'react-native';

if (Platform.OS === 'ios') {
  // iOS-specific code
}

Platform.Version
// iOS: '16.0', Android: 33 (API level)`}
            </Text>
          </DemoBox>
          <InfoBox
            title="What is Platform.OS?"
            items={[
              'Platform.OS returns a string: "ios", "android", or "web" -- use it for platform-specific logic',
              'Platform.Version gives the OS version: a string on iOS (e.g. "16.0") and a number on Android (API level, e.g. 33)',
              'Use it for conditional rendering, platform-specific styles, or feature detection',
            ]}
          />
        </Section>

        {/* ── Platform.select ── */}
        <Section
          title="Platform.select"
          description="Return different values per platform — cleaner than if/else chains."
        >
          <DemoBox>
            <View
              style={[
                styles.selectDemo,
                {
                  backgroundColor: Platform.select({
                    ios: '#007AFF',
                    android: '#3DDC84',
                    default: theme.primary,
                  }),
                },
              ]}
            >
              <Text style={styles.selectDemoText}>
                {Platform.select({
                  ios: 'iOS style',
                  android: 'Material style',
                  default: 'Default style',
                })}
              </Text>
            </View>
            <Text style={[styles.codeBlock, { color: theme.text, backgroundColor: theme.primaryLight, marginTop: 12 }]}>
              {`const styles = StyleSheet.create({
  container: {
    ...Platform.select({
      ios: {
        shadowColor: '#000',
        shadowOffset: { width: 0, height: 2 },
        shadowOpacity: 0.1,
        shadowRadius: 4,
      },
      android: {
        elevation: 4,
      },
    }),
  },
});`}
            </Text>
          </DemoBox>
          <InfoBox
            variant="analogy"
            title="Web Analogy"
            items={[
              'Platform.select is like CSS @media queries, but instead of screen size it branches on the operating system',
              'Just as @media (prefers-color-scheme: dark) picks styles by theme, Platform.select picks values by OS',
              'Cleaner than if/else chains when you just need different values per platform',
            ]}
          />
          <InfoBox
            variant="tip"
            title="Pro Tip"
            items={[
              'Use Platform.select for style differences (shadows on iOS use shadowColor, Android uses elevation)',
              'Always provide a "default" key as fallback for web or future platforms',
              'For complex logic differences, prefer platform-specific files (.ios.tsx / .android.tsx) over long select blocks',
            ]}
          />
        </Section>

        {/* ── Dimensions ── */}
        <Section
          title="useWindowDimensions"
          description="Reactive hook that updates on rotation or window resize. Better than static Dimensions.get()."
        >
          <DemoBox label="Current Window">
            <View style={styles.dimGrid}>
              <View style={[styles.dimBox, { backgroundColor: theme.primaryLight }]}>
                <Text style={[styles.dimLabel, { color: theme.textTertiary }]}>Width</Text>
                <Text style={[styles.dimValue, { color: theme.primary }]}>{Math.round(width)}</Text>
              </View>
              <View style={[styles.dimBox, { backgroundColor: theme.primaryLight }]}>
                <Text style={[styles.dimLabel, { color: theme.textTertiary }]}>Height</Text>
                <Text style={[styles.dimValue, { color: theme.primary }]}>{Math.round(height)}</Text>
              </View>
              <View style={[styles.dimBox, { backgroundColor: theme.primaryLight }]}>
                <Text style={[styles.dimLabel, { color: theme.textTertiary }]}>Ratio</Text>
                <Text style={[styles.dimValue, { color: theme.primary }]}>
                  {(height / width).toFixed(2)}
                </Text>
              </View>
              <View style={[styles.dimBox, { backgroundColor: theme.primaryLight }]}>
                <Text style={[styles.dimLabel, { color: theme.textTertiary }]}>Pixel Ratio</Text>
                <Text style={[styles.dimValue, { color: theme.primary }]}>
                  {Platform.OS === 'web' ? 'N/A' : '≥2'}
                </Text>
              </View>
            </View>
          </DemoBox>
          <InfoBox
            title="Responsive Layouts"
            items={[
              'useWindowDimensions is a hook that re-renders your component when the screen size changes',
              'It updates on device rotation, split-screen mode, or window resize (web)',
              'Prefer it over Dimensions.get("window") which gives a static snapshot that never updates',
            ]}
          />
          <InfoBox
            variant="analogy"
            title="Web Analogy"
            items={[
              'useWindowDimensions is like window.innerWidth/innerHeight but reactive -- as a hook, it triggers re-renders automatically',
              'Use it the way you would use CSS media queries: change layouts based on available width',
              'Example: show a sidebar on tablets (width > 768) and a bottom tab on phones',
            ]}
          />
        </Section>

        {/* ── Safe Area ── */}
        <Section
          title="Safe Area Insets"
          description="useSafeAreaInsets() gives top/bottom/left/right padding to avoid notches and navigation bars."
        >
          <DemoBox label="Current Insets">
            <View style={styles.insetsGrid}>
              {(['top', 'right', 'bottom', 'left'] as const).map((side) => (
                <View key={side} style={[styles.insetBox, { backgroundColor: theme.primaryLight }]}>
                  <Text style={[styles.insetLabel, { color: theme.textTertiary }]}>{side}</Text>
                  <Text style={[styles.insetValue, { color: theme.primary }]}>{insets[side]}px</Text>
                </View>
              ))}
            </View>
            <Text style={[styles.codeBlock, { color: theme.text, backgroundColor: theme.primaryLight, marginTop: 12 }]}>
              {`import { useSafeAreaInsets }
  from 'react-native-safe-area-context';

const insets = useSafeAreaInsets();

// Apply as padding:
<View style={{ paddingTop: insets.top }}>
  {/* Content safe from notch */}
</View>`}
            </Text>
          </DemoBox>
          <InfoBox
            title="Why Safe Areas Matter"
            items={[
              'Modern phones have notches, dynamic islands, rounded corners, and home indicators',
              'Without safe area insets, your content can be hidden behind these hardware features',
              'useSafeAreaInsets() returns { top, bottom, left, right } in pixels -- apply as padding',
              'This is mainly an iOS concern -- Android handles it with the translucent status bar setting',
            ]}
          />
          <InfoBox
            variant="warning"
            title="Common Mistake"
            items={[
              'Do not hardcode padding values (e.g. paddingTop: 44) -- different devices have different inset sizes',
              'Wrap your app root in SafeAreaProvider from react-native-safe-area-context',
              'Use SafeAreaView for simple cases, useSafeAreaInsets() when you need fine-grained control',
            ]}
          />
        </Section>

        {/* ── StatusBar ── */}
        <Section
          title="StatusBar"
          description="Control the system status bar appearance — style, background color, and visibility."
        >
          <DemoBox>
            <Text style={[styles.codeBlock, { color: theme.text, backgroundColor: theme.primaryLight }]}>
              {`import { StatusBar } from 'react-native';

// Imperative API:
StatusBar.setBarStyle('light-content');
StatusBar.setBackgroundColor('#000');

// Component API:
<StatusBar
  barStyle="dark-content"
  backgroundColor="transparent"
  translucent={true}
/>`}
            </Text>
          </DemoBox>
          <InfoBox
            title="StatusBar Explained"
            items={[
              'The status bar shows time, battery, and signal -- you control its text color and background',
              'barStyle: "dark-content" = dark text (for light backgrounds), "light-content" = white text (for dark backgrounds)',
              'translucent={true} on Android lets your app draw behind the status bar (iOS does this by default)',
              'Use the component API (<StatusBar />) for per-screen settings, imperative API for one-off changes',
            ]}
          />
        </Section>

        {/* ── Platform-Specific Files ── */}
        <Section
          title="Platform-Specific Files"
          description="React Native auto-resolves .ios.tsx and .android.tsx files — split complex platform code into separate files."
        >
          <DemoBox>
            {[
              ['Button.tsx', 'Shared/fallback implementation'],
              ['Button.ios.tsx', 'Auto-used on iOS'],
              ['Button.android.tsx', 'Auto-used on Android'],
              ['Button.web.tsx', 'Auto-used on Web'],
            ].map(([file, desc]) => (
              <View key={file} style={[styles.fileRow, { borderBottomColor: theme.border }]}>
                <Text style={[styles.fileName, { color: theme.primary }]}>{file}</Text>
                <Text style={[styles.fileDesc, { color: theme.textSecondary }]}>{desc}</Text>
              </View>
            ))}
          </DemoBox>
          <InfoBox
            title="How File Resolution Works"
            items={[
              'When you import "./Button", React Native looks for Button.ios.tsx on iOS and Button.android.tsx on Android',
              'If no platform-specific file exists, it falls back to Button.tsx (the default)',
              'This is built into the Metro bundler -- no configuration needed',
              'Use this pattern for components with fundamentally different native behavior (e.g. date pickers, maps)',
            ]}
          />
          <InfoBox
            variant="tip"
            title="When to Use Platform Files vs Platform.select"
            items={[
              'Small style differences -> Platform.select (inline, keeps code together)',
              'Different component trees or logic -> separate .ios.tsx / .android.tsx files',
              'Rule of thumb: if the if/else block is longer than 10 lines, split into separate files',
            ]}
          />
        </Section>
      </LessonScreen>
    </>
  );
}

const styles = StyleSheet.create({
  platformBadge: {
    paddingVertical: 12,
    paddingHorizontal: 20,
    borderRadius: 10,
    alignSelf: 'center',
  },
  platformBadgeText: {
    color: '#FFF',
    fontWeight: '700',
    fontSize: 18,
  },
  codeBlock: {
    fontFamily: 'monospace',
    fontSize: 13,
    lineHeight: 20,
    padding: 12,
    borderRadius: 8,
  },
  selectDemo: {
    paddingVertical: 16,
    borderRadius: 10,
    alignItems: 'center',
  },
  selectDemoText: {
    color: '#FFF',
    fontWeight: '700',
    fontSize: 16,
  },
  dimGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
  },
  dimBox: {
    flex: 1,
    minWidth: '40%',
    padding: 12,
    borderRadius: 8,
    alignItems: 'center',
  },
  dimLabel: {
    fontSize: 11,
    textTransform: 'uppercase',
    fontWeight: '600',
  },
  dimValue: {
    fontSize: 22,
    fontWeight: '800',
    marginTop: 4,
  },
  insetsGrid: {
    flexDirection: 'row',
    gap: 8,
  },
  insetBox: {
    flex: 1,
    padding: 10,
    borderRadius: 8,
    alignItems: 'center',
  },
  insetLabel: {
    fontSize: 11,
    textTransform: 'uppercase',
    fontWeight: '600',
  },
  insetValue: {
    fontSize: 16,
    fontWeight: '700',
    marginTop: 4,
  },
  fileRow: {
    paddingVertical: 8,
    borderBottomWidth: 1,
  },
  fileName: {
    fontFamily: 'monospace',
    fontSize: 14,
    fontWeight: '600',
  },
  fileDesc: {
    fontSize: 13,
    marginTop: 2,
  },
});
