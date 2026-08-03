import { View, Text, Pressable, StyleSheet } from 'react-native';
import { Stack, useRouter, useLocalSearchParams, Link } from 'expo-router';
import { LessonScreen } from '@/components/LessonScreen';
import { Section } from '@/components/Section';
import { DemoBox } from '@/components/DemoBox';
import { InfoBox } from '@/components/InfoBox';
import { useTheme } from '@/context/ThemeContext';

export default function NavigationDemoLesson() {
  const { theme } = useTheme();
  const router = useRouter();
  const params = useLocalSearchParams<{ from?: string }>();

  return (
    <>
      <Stack.Screen options={{ title: '05 · Navigation' }} />
      <LessonScreen>
        {/* ── Expo Router Basics ── */}
        <Section
          title="File-Based Routing"
          description="Expo Router maps files in app/ to routes automatically. Each file becomes a screen."
        >
          <DemoBox>
            {[
              ['app/index.tsx', '→  /  (home screen)'],
              ['app/_layout.tsx', '→  Root layout wrapper'],
              ['app/lessons/_layout.tsx', '→  Nested stack for /lessons/*'],
              ['app/lessons/core-components.tsx', '→  /lessons/core-components'],
              ['app/[id].tsx', '→  /anything  (dynamic route)'],
              ['app/(tabs)/_layout.tsx', '→  Tab navigator group'],
            ].map(([file, desc]) => (
              <View key={file} style={[styles.routeRow, { borderBottomColor: theme.border }]}>
                <Text style={[styles.routeFile, { color: theme.primary }]}>{file}</Text>
                <Text style={[styles.routeDesc, { color: theme.textSecondary }]}>{desc}</Text>
              </View>
            ))}
          </DemoBox>
          <InfoBox
            variant="analogy"
            title="Coming from Next.js?"
            items={[
              'Expo Router is the Next.js App Router for mobile -- same file-based concept',
              'app/ folder = pages/ or app/ in Next.js -- each file becomes a route',
              'Dynamic routes use [param].tsx just like Next.js uses [param]/page.tsx',
              '_layout.tsx = layout.tsx in Next.js -- wraps child routes with shared UI',
            ]}
          />
          <InfoBox
            title="How File-Based Routing Works"
            items={[
              'The file system IS your route config -- no manual route registration needed',
              'Nested folders create nested navigators automatically',
              'index.tsx in any folder becomes the default route for that path',
              'This replaces React Navigation\'s manual Stack.Screen configuration',
            ]}
          />
        </Section>

        {/* ── Programmatic Navigation ── */}
        <Section
          title="Programmatic Navigation"
          description="useRouter() gives push, replace, back, and canGoBack methods."
        >
          <DemoBox label="router Methods">
            <Pressable
              onPress={() =>
                router.push({
                  pathname: '/lessons/navigation-demo',
                  params: { from: 'push' },
                })
              }
              style={[styles.navBtn, { backgroundColor: theme.primary }]}
            >
              <Text style={styles.navBtnText}>router.push (adds to stack)</Text>
            </Pressable>
            <Pressable
              onPress={() => router.back()}
              style={[styles.navBtn, { backgroundColor: theme.secondary }]}
            >
              <Text style={styles.navBtnText}>router.back()</Text>
            </Pressable>
            {params.from && (
              <View style={[styles.paramBox, { backgroundColor: theme.primaryLight }]}>
                <Text style={[styles.paramText, { color: theme.primary }]}>
                  Received param: from = "{params.from}"
                </Text>
              </View>
            )}
          </DemoBox>
          <InfoBox
            title="Stack Navigator = Stack of Cards"
            items={[
              'Think of screens as a stack of playing cards -- push adds a card on top',
              'router.push() = place a new card on the stack (user can swipe/tap back)',
              'router.replace() = swap the current card (no going back to it)',
              'router.back() = remove the top card, revealing the one below',
              'router.canGoBack() = check if there are cards underneath',
            ]}
          />
          <InfoBox
            variant="tip"
            title="push vs replace"
            items={[
              'push: Normal navigation -- user should be able to go back (e.g., list to detail)',
              'replace: Auth flows -- after login, replace the login screen so Back doesn\'t return to it',
              'replace: Redirects -- when the current screen is just a routing step, not a destination',
            ]}
          />
        </Section>

        {/* ── Link Component ── */}
        <Section
          title="Link Component"
          description="Declarative navigation — like <a> in web. Supports href strings or objects."
        >
          <DemoBox label="Declarative Links">
            <Link
              href="/lessons/core-components"
              style={[styles.linkBtn, { borderColor: theme.primary }]}
            >
              <Text style={[styles.linkBtnText, { color: theme.primary }]}>
                Go to Core Components →
              </Text>
            </Link>
            <Link
              href="/lessons/styling-flexbox"
              style={[styles.linkBtn, { borderColor: theme.secondary }]}
            >
              <Text style={[styles.linkBtnText, { color: theme.secondary }]}>
                Go to Styling →
              </Text>
            </Link>
          </DemoBox>
          <InfoBox
            variant="analogy"
            title="Web Analogy"
            items={[
              'Link in Expo Router works like <a> in HTML or <Link> in Next.js',
              'The href prop is like the href attribute -- pass string paths or route objects',
              'Declarative: you say WHERE to go, the framework handles HOW',
              'Use Link for static navigation, useRouter() for dynamic/programmatic cases',
            ]}
          />
        </Section>

        {/* ── Search Params ── */}
        <Section
          title="Search Params"
          description="useLocalSearchParams reads query/search params from the current route."
        >
          <DemoBox>
            <Text style={[styles.codeBlock, { color: theme.text, backgroundColor: theme.primaryLight }]}>
              {`// Read params from URL
const params = useLocalSearchParams<{
  from?: string;
}>();

// Navigate with params
router.push({
  pathname: '/lessons/navigation-demo',
  params: { from: 'push' },
});`}
            </Text>
          </DemoBox>
          <InfoBox
            variant="analogy"
            title="Like Query Strings in Web"
            items={[
              'Search params = query strings (?key=value) you already know from web URLs',
              'useLocalSearchParams() is like new URLSearchParams(window.location.search)',
              'Params are typed with generics: useLocalSearchParams<{ from?: string }>()',
              'Unlike web, params can also come from dynamic route segments like [id].tsx',
            ]}
          />
        </Section>

        {/* ── Screen Options ── */}
        <Section
          title="Screen Options"
          description="Customize headers per-screen using Stack.Screen options."
        >
          <DemoBox>
            <Text style={[styles.codeBlock, { color: theme.text, backgroundColor: theme.primaryLight }]}>
              {`<Stack.Screen
  options={{
    title: 'My Screen',
    headerShown: true,
    headerStyle: { backgroundColor: '#fff' },
    headerTintColor: '#000',
    headerRight: () => <Button />,
    presentation: 'modal',
    animation: 'slide_from_right',
  }}
/>`}
            </Text>
          </DemoBox>
          <InfoBox
            variant="tip"
            title="Handy Screen Options"
            items={[
              'title: sets the header bar text for this screen',
              'headerShown: false hides the header entirely (for custom headers)',
              'presentation: "modal" slides the screen up from the bottom',
              'animation: controls the transition -- slide_from_right, fade, none',
              'Set defaults in _layout.tsx and override per-screen with <Stack.Screen />',
            ]}
          />
        </Section>

        {/* ── Layout Groups ── */}
        <Section
          title="Layout Groups"
          description="Parenthesized folders like (tabs) or (auth) create layout groups without affecting the URL."
        >
          <DemoBox>
            {[
              ['(tabs)', 'Tab navigator — shared bottom tabs'],
              ['(auth)', 'Auth flow group — login, register, forgot'],
              ['(drawer)', 'Drawer navigator — side menu'],
              ['_layout.tsx', 'Layout file in each group defines the navigator type'],
            ].map(([name, desc]) => (
              <View key={name} style={[styles.routeRow, { borderBottomColor: theme.border }]}>
                <Text style={[styles.routeFile, { color: theme.primary }]}>{name}</Text>
                <Text style={[styles.routeDesc, { color: theme.textSecondary }]}>{desc}</Text>
              </View>
            ))}
          </DemoBox>
          <InfoBox
            title="Understanding _layout.tsx"
            items={[
              '_layout.tsx defines the navigator type for its folder (Stack, Tabs, Drawer)',
              'It wraps all sibling route files -- like a shared frame around child pages',
              'Parenthesized folders like (tabs) group routes WITHOUT affecting the URL path',
              '(tabs)/home.tsx is accessed at /home, NOT /(tabs)/home',
              'Use groups to apply different navigators to different sections of your app',
            ]}
          />
          <InfoBox
            variant="warning"
            title="Common Routing Gotcha"
            items={[
              'Every folder with route files needs its own _layout.tsx',
              'Without one, the folder\'s routes won\'t render properly',
              'The root app/_layout.tsx is required -- it\'s the entry point of navigation',
            ]}
          />
        </Section>
      </LessonScreen>
    </>
  );
}

const styles = StyleSheet.create({
  routeRow: {
    paddingVertical: 8,
    borderBottomWidth: 1,
  },
  routeFile: {
    fontFamily: 'monospace',
    fontSize: 13,
    fontWeight: '600',
  },
  routeDesc: {
    fontSize: 13,
    marginTop: 2,
  },
  navBtn: {
    paddingVertical: 14,
    borderRadius: 10,
    alignItems: 'center',
    marginBottom: 8,
  },
  navBtnText: {
    color: '#FFF',
    fontWeight: '600',
    fontSize: 14,
  },
  paramBox: {
    padding: 12,
    borderRadius: 8,
  },
  paramText: {
    fontWeight: '600',
    fontSize: 14,
    fontFamily: 'monospace',
  },
  linkBtn: {
    paddingVertical: 12,
    borderRadius: 10,
    alignItems: 'center',
    borderWidth: 2,
    marginBottom: 8,
  },
  linkBtnText: {
    fontWeight: '600',
    fontSize: 14,
  },
  codeBlock: {
    fontFamily: 'monospace',
    fontSize: 13,
    lineHeight: 20,
    padding: 12,
    borderRadius: 8,
    overflow: 'hidden',
  },
});
