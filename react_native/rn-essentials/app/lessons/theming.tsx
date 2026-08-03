import { useState } from 'react';
import { View, Text, Pressable, Switch, useColorScheme, StyleSheet } from 'react-native';
import { Stack } from 'expo-router';
import { LessonScreen } from '@/components/LessonScreen';
import { Section } from '@/components/Section';
import { DemoBox } from '@/components/DemoBox';
import { InfoBox } from '@/components/InfoBox';
import { useTheme } from '@/context/ThemeContext';
import { Colors } from '@/constants/colors';

function ThemePreview({ mode }: { mode: 'light' | 'dark' }) {
  const colors = Colors[mode];
  return (
    <View style={[styles.previewCard, { backgroundColor: colors.background, borderColor: colors.border }]}>
      <View style={[styles.previewHeader, { backgroundColor: colors.surface }]}>
        <View style={[styles.previewDot, { backgroundColor: colors.primary }]} />
        <View style={[styles.previewBar, { backgroundColor: colors.textTertiary }]} />
      </View>
      <View style={styles.previewBody}>
        <View style={[styles.previewLine, { backgroundColor: colors.text, width: '80%' }]} />
        <View style={[styles.previewLine, { backgroundColor: colors.textSecondary, width: '60%' }]} />
        <View style={[styles.previewBtn, { backgroundColor: colors.primary }]}>
          <Text style={{ color: '#FFF', fontSize: 10, fontWeight: '600' }}>Button</Text>
        </View>
      </View>
      <Text style={[styles.previewLabel, { color: colors.textTertiary }]}>{mode}</Text>
    </View>
  );
}

export default function ThemingLesson() {
  const { theme, mode, isDark, setMode, toggle } = useTheme();
  const systemScheme = useColorScheme();
  const [demoSwitch, setDemoSwitch] = useState(false);

  return (
    <>
      <Stack.Screen options={{ title: '16 · Theming & Dark Mode' }} />
      <LessonScreen>
        {/* ── useColorScheme ── */}
        <Section
          title="useColorScheme"
          description="Built-in hook that returns 'light', 'dark', or null based on system preference."
        >
          <DemoBox label={`System preference: ${systemScheme ?? 'null'}`}>
            <Text style={[styles.codeBlock, { color: theme.text, backgroundColor: theme.primaryLight }]}>
              {`import { useColorScheme } from 'react-native';

const scheme = useColorScheme();
// Returns: 'light' | 'dark' | null

// Use it to pick colors:
const bg = scheme === 'dark'
  ? '#1F2937' : '#F8F9FA';`}
            </Text>
          </DemoBox>
          <InfoBox
            title="How useColorScheme Works"
            items={[
              'useColorScheme() reads the OS-level dark/light preference (Settings > Display on the device)',
              'Returns "light", "dark", or null (if the OS does not report a preference)',
              'It is a reactive hook -- when the user toggles system dark mode, your component re-renders automatically',
              'On its own it just gives you a string -- YOU decide what to do with it (pick colors, swap themes)',
            ]}
          />
          <InfoBox
            variant="analogy"
            title="Web Analogy"
            items={[
              'useColorScheme() is the React Native version of the CSS prefers-color-scheme media query',
              'Just as @media (prefers-color-scheme: dark) { ... } swaps CSS rules, this hook lets you swap JS values reactively',
            ]}
          />
        </Section>

        {/* ── Theme Previews ── */}
        <Section
          title="Light vs Dark"
          description="Side-by-side preview of both themes using the same color constants."
        >
          <DemoBox>
            <View style={styles.previewRow}>
              <ThemePreview mode="light" />
              <ThemePreview mode="dark" />
            </View>
          </DemoBox>
          <InfoBox
            title="Why Theme Objects Beat Hardcoded Colors"
            items={[
              'Hardcoded: style={{ color: "#1F2937" }} -- have to find-and-replace across 50 files to change it',
              'Theme object: style={{ color: theme.text }} -- change once in the Colors constant, updates everywhere',
              'Makes dark mode trivial: just swap the entire color object, every component adapts automatically',
              'Bonus: TypeScript catches typos -- theme.txet is a compile error, "#1F2937" typos compile fine',
            ]}
          />
        </Section>

        {/* ── Theme Mode Switcher ── */}
        <Section
          title="Theme Mode"
          description="Switch between system, light, and dark mode. The whole app re-renders with the new palette."
        >
          <DemoBox label={`Current mode: ${mode} · Resolved: ${isDark ? 'dark' : 'light'}`}>
            <View style={styles.modeRow}>
              {(['system', 'light', 'dark'] as const).map((m) => (
                <Pressable
                  key={m}
                  onPress={() => setMode(m)}
                  style={[
                    styles.modeBtn,
                    { backgroundColor: mode === m ? theme.primary : theme.primaryLight },
                  ]}
                >
                  <Text
                    style={{
                      color: mode === m ? '#FFF' : theme.primary,
                      fontWeight: '600',
                    }}
                  >
                    {m === 'system' ? '⚙️ System' : m === 'light' ? '☀️ Light' : '🌙 Dark'}
                  </Text>
                </Pressable>
              ))}
            </View>
          </DemoBox>
          <InfoBox
            variant="tip"
            title="Three-Way Mode Pattern"
            items={[
              '"system" follows the OS preference (most users want this -- respect their choice)',
              '"light" / "dark" let power users override the OS setting with explicit control',
              'Store the user\'s choice in AsyncStorage so it persists across app restarts',
              'Default to "system" -- it is the most accessible and respectful option',
            ]}
          />
        </Section>

        {/* ── Context Pattern ── */}
        <Section
          title="Theme Context Pattern"
          description="The recommended approach: a ThemeContext that wraps the app and provides colors + toggle."
        >
          <DemoBox>
            <Text style={[styles.codeBlock, { color: theme.text, backgroundColor: theme.primaryLight }]}>
              {`// 1. Define color palettes
const Colors = {
  light: { bg: '#FFF', text: '#000', ... },
  dark:  { bg: '#111', text: '#FFF', ... },
};

// 2. Create context
const ThemeContext = createContext(null);

// 3. Provider resolves system preference
function ThemeProvider({ children }) {
  const system = useColorScheme();
  const [mode, setMode] = useState('system');
  const isDark = mode === 'system'
    ? system === 'dark' : mode === 'dark';
  const theme = isDark
    ? Colors.dark : Colors.light;
  return (
    <ThemeContext.Provider
      value={{ theme, isDark, toggle }}>
      {children}
    </ThemeContext.Provider>
  );
}

// 4. Consume anywhere
const { theme } = useTheme();
<View style={{ backgroundColor: theme.bg }}>
  <Text style={{ color: theme.text }}>
    Hello
  </Text>
</View>`}
            </Text>
          </DemoBox>
          <InfoBox
            title="The ThemeProvider Pattern"
            items={[
              '1. Define light and dark color palettes as plain objects',
              '2. Create a React Context that holds the theme value, mode, and toggle function',
              '3. The Provider reads useColorScheme() and resolves system vs manual mode',
              '4. Any component calls useTheme() to get the current colors -- no prop drilling needed',
            ]}
          />
          <InfoBox
            variant="analogy"
            title="Web Analogy"
            items={[
              'ThemeProvider is like CSS custom properties (variables) but in JavaScript -- define once, use everywhere',
              'Just as :root { --bg: white } and [data-theme="dark"] { --bg: black } swap CSS vars, ThemeProvider swaps the entire color object',
              'Context replaces prop drilling, the same way CSS variables eliminate repeating color values in every selector',
            ]}
          />
        </Section>

        {/* ── Themed Components ── */}
        <Section
          title="Themed Components"
          description="Using theme colors dynamically — all these elements respond to the mode switch above."
        >
          <DemoBox label="Live Themed UI">
            <View style={[styles.themedCard, { backgroundColor: theme.surface, borderColor: theme.border }]}>
              <Text style={[styles.themedTitle, { color: theme.text }]}>Card Title</Text>
              <Text style={{ color: theme.textSecondary, lineHeight: 20 }}>
                Card body text adapts to the current theme. All colors come from the theme context.
              </Text>
              <View style={styles.themedRow}>
                <View style={[styles.themedTag, { backgroundColor: theme.primaryLight }]}>
                  <Text style={{ color: theme.primary, fontWeight: '600', fontSize: 12 }}>
                    Primary
                  </Text>
                </View>
                <View style={[styles.themedTag, { backgroundColor: theme.success + '20' }]}>
                  <Text style={{ color: theme.success, fontWeight: '600', fontSize: 12 }}>
                    Success
                  </Text>
                </View>
                <View style={[styles.themedTag, { backgroundColor: theme.error + '20' }]}>
                  <Text style={{ color: theme.error, fontWeight: '600', fontSize: 12 }}>
                    Error
                  </Text>
                </View>
              </View>
            </View>

            <View style={styles.switchRow}>
              <Text style={{ color: theme.text }}>Toggle switch</Text>
              <Switch
                value={demoSwitch}
                onValueChange={setDemoSwitch}
                trackColor={{ false: theme.border, true: theme.primary }}
              />
            </View>

            <Pressable style={[styles.themedBtn, { backgroundColor: theme.primary }]}>
              <Text style={{ color: '#FFF', fontWeight: '600' }}>Primary Button</Text>
            </Pressable>
            <Pressable style={[styles.themedBtnOutline, { borderColor: theme.primary }]}>
              <Text style={{ color: theme.primary, fontWeight: '600' }}>Outline Button</Text>
            </Pressable>
          </DemoBox>
        </Section>

        {/* ── Color Palette ── */}
        <Section
          title="Current Palette"
          description="All color values available in the current theme."
        >
          <DemoBox>
            <View style={styles.paletteGrid}>
              {Object.entries(theme).map(([name, color]) => (
                <View key={name} style={styles.paletteItem}>
                  <View style={[styles.paletteColor, { backgroundColor: color }]} />
                  <Text style={[styles.paletteName, { color: theme.textSecondary }]}>{name}</Text>
                </View>
              ))}
            </View>
          </DemoBox>
          <InfoBox
            variant="tip"
            title="Color Palette Design Tips"
            items={[
              'Keep semantic names (text, textSecondary, surface) not color names (gray, blue) -- intent over appearance',
              'Test contrast ratios -- WCAG AA requires 4.5:1 for normal text, 3:1 for large text',
              'Dark mode is NOT just inverting colors -- dark backgrounds need slightly muted text, not pure white',
              'Include status colors (success, error, warning, info) for consistent feedback across the entire app',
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
  previewRow: {
    flexDirection: 'row',
    gap: 12,
  },
  previewCard: {
    flex: 1,
    borderRadius: 12,
    borderWidth: 1,
    overflow: 'hidden',
  },
  previewHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    padding: 8,
    gap: 6,
  },
  previewDot: {
    width: 8,
    height: 8,
    borderRadius: 4,
  },
  previewBar: {
    flex: 1,
    height: 6,
    borderRadius: 3,
  },
  previewBody: {
    padding: 8,
    gap: 6,
  },
  previewLine: {
    height: 4,
    borderRadius: 2,
  },
  previewBtn: {
    paddingVertical: 4,
    paddingHorizontal: 8,
    borderRadius: 4,
    alignSelf: 'flex-start',
    marginTop: 4,
  },
  previewLabel: {
    textAlign: 'center',
    fontSize: 11,
    paddingVertical: 4,
  },
  modeRow: {
    flexDirection: 'row',
    gap: 8,
  },
  modeBtn: {
    flex: 1,
    paddingVertical: 12,
    borderRadius: 10,
    alignItems: 'center',
  },
  themedCard: {
    padding: 16,
    borderRadius: 12,
    borderWidth: 1,
    gap: 8,
  },
  themedTitle: {
    fontSize: 18,
    fontWeight: '700',
  },
  themedRow: {
    flexDirection: 'row',
    gap: 8,
    marginTop: 4,
  },
  themedTag: {
    paddingHorizontal: 10,
    paddingVertical: 4,
    borderRadius: 12,
  },
  switchRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginTop: 12,
  },
  themedBtn: {
    paddingVertical: 14,
    borderRadius: 10,
    alignItems: 'center',
    marginTop: 8,
  },
  themedBtnOutline: {
    paddingVertical: 14,
    borderRadius: 10,
    alignItems: 'center',
    borderWidth: 2,
    marginTop: 8,
  },
  paletteGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
  },
  paletteItem: {
    alignItems: 'center',
    width: '22%',
  },
  paletteColor: {
    width: 36,
    height: 36,
    borderRadius: 8,
  },
  paletteName: {
    fontSize: 9,
    marginTop: 4,
    textAlign: 'center',
  },
});
