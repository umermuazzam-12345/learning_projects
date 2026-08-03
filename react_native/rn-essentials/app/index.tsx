import { View, Text, FlatList, Pressable, Linking, StyleSheet } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { useTheme } from '@/context/ThemeContext';
import { LessonCard } from '@/components/LessonCard';
import { lessons } from '@/constants/lessons';
import { Lesson } from '@/types';

const DIRECTORY_TREE = [
  { indent: 0, name: 'rn-essentials/', desc: 'Project root' },
  { indent: 1, name: 'app/', desc: 'All screens (file-based routing)' },
  { indent: 2, name: '_layout.tsx', desc: 'Root layout — wraps ThemeProvider + Stack navigator' },
  { indent: 2, name: 'index.tsx', desc: 'Home screen (this page)' },
  { indent: 2, name: 'lessons/', desc: 'All 16 lesson screens' },
  { indent: 3, name: '_layout.tsx', desc: 'Nested Stack for lesson screens' },
  { indent: 3, name: 'core-components.tsx', desc: '→ /lessons/core-components' },
  { indent: 3, name: '...15 more files', desc: 'One file per lesson' },
  { indent: 1, name: 'components/', desc: 'Reusable UI pieces' },
  { indent: 2, name: 'DemoBox.tsx', desc: 'Card wrapper for interactive demos' },
  { indent: 2, name: 'InfoBox.tsx', desc: 'Colored box for explanations & tips' },
  { indent: 2, name: 'LessonCard.tsx', desc: 'Grid card on home screen' },
  { indent: 2, name: 'LessonScreen.tsx', desc: 'ScrollView wrapper for all lessons' },
  { indent: 2, name: 'Section.tsx', desc: 'Title + description + content block' },
  { indent: 1, name: 'constants/', desc: 'Static data & config' },
  { indent: 2, name: 'colors.ts', desc: 'Light & dark theme palettes' },
  { indent: 2, name: 'lessons.ts', desc: 'Lesson metadata (title, icon, route)' },
  { indent: 1, name: 'context/', desc: 'React Context providers' },
  { indent: 2, name: 'ThemeContext.tsx', desc: 'Theme state (system / light / dark)' },
  { indent: 1, name: 'hooks/', desc: 'Custom hooks' },
  { indent: 2, name: 'useDebounce.ts', desc: 'Debounce a value by delay' },
  { indent: 2, name: 'useFetch.ts', desc: 'Generic data fetching hook' },
  { indent: 2, name: 'useForm.ts', desc: 'Form state + validation' },
  { indent: 2, name: 'useToggle.ts', desc: 'Boolean toggle shortcut' },
  { indent: 2, name: 'useCountdown.ts', desc: 'Countdown timer hook' },
  { indent: 1, name: 'types/', desc: 'TypeScript interfaces' },
  { indent: 2, name: 'index.ts', desc: 'Lesson, User, Post, Todo, FormErrors' },
  { indent: 1, name: 'app.json', desc: 'Expo config (scheme, plugins, icons)' },
  { indent: 1, name: 'tsconfig.json', desc: 'TypeScript config (strict, path aliases)' },
  { indent: 1, name: 'babel.config.js', desc: 'Babel + Reanimated plugin' },
];

interface Resource {
  title: string;
  url: string;
  desc: string;
  tag: string;
}

const RESOURCES: { section: string; items: Resource[] }[] = [
  {
    section: 'Official Docs (Start Here)',
    items: [
      {
        title: 'React Native Docs',
        url: 'https://reactnative.dev/docs/getting-started',
        desc: 'Core components, APIs, and guides — your primary reference',
        tag: 'Docs',
      },
      {
        title: 'Expo Docs',
        url: 'https://docs.expo.dev/',
        desc: 'Expo framework, SDK modules, routing, and deployment',
        tag: 'Docs',
      },
      {
        title: 'Expo Router Docs',
        url: 'https://docs.expo.dev/router/introduction/',
        desc: 'File-based routing — layouts, tabs, stacks, and deep linking',
        tag: 'Docs',
      },
      {
        title: 'TypeScript Handbook',
        url: 'https://www.typescriptlang.org/docs/handbook/',
        desc: 'TS fundamentals — generics, utility types, narrowing',
        tag: 'Docs',
      },
    ],
  },
  {
    section: 'Video Courses',
    items: [
      {
        title: 'The Ultimate React Native Course',
        url: 'https://codewithmosh.com/p/the-ultimate-react-native-course',
        desc: 'Mosh Hamedani — full beginner-to-advanced RN course',
        tag: 'Paid',
      },
      {
        title: 'React Native by Academind',
        url: 'https://www.youtube.com/playlist?list=PL4cUxeGkcC9ixPU-QkScoRBVxtPPzVjrQ',
        desc: 'Maximilian — comprehensive YouTube playlist (free)',
        tag: 'Free',
      },
      {
        title: 'Simon Grimm (Galaxies.dev)',
        url: 'https://www.youtube.com/@galaxaboriesdev',
        desc: 'Weekly RN tutorials — Expo, animations, real-world apps',
        tag: 'Free',
      },
      {
        title: 'William Candillon',
        url: 'https://www.youtube.com/@wcandillon',
        desc: '"Can it be done in React Native?" — advanced animations',
        tag: 'Free',
      },
    ],
  },
  {
    section: 'Libraries to Know',
    items: [
      {
        title: 'React Navigation',
        url: 'https://reactnavigation.org/',
        desc: 'The standard navigation library (Expo Router is built on top of it)',
        tag: 'Nav',
      },
      {
        title: 'React Native Reanimated',
        url: 'https://docs.swmansion.com/react-native-reanimated/',
        desc: 'Advanced animations running on the UI thread — 60fps guaranteed',
        tag: 'Anim',
      },
      {
        title: 'React Native Gesture Handler',
        url: 'https://docs.swmansion.com/react-native-gesture-handler/',
        desc: 'Native-driven gestures — swipe, pinch, drag, and long press',
        tag: 'Touch',
      },
      {
        title: 'NativeWind (Tailwind for RN)',
        url: 'https://www.nativewind.dev/',
        desc: 'Use Tailwind CSS classes in React Native — speeds up styling',
        tag: 'Style',
      },
      {
        title: 'Zustand',
        url: 'https://zustand-demo.pmnd.rs/',
        desc: 'Lightweight state management — simpler than Redux, powerful enough for most apps',
        tag: 'State',
      },
      {
        title: 'TanStack Query (React Query)',
        url: 'https://tanstack.com/query/latest',
        desc: 'Server state management — caching, background refetch, pagination',
        tag: 'Data',
      },
    ],
  },
  {
    section: 'Practice & Community',
    items: [
      {
        title: 'Expo Snack',
        url: 'https://snack.expo.dev/',
        desc: 'Browser-based RN playground — prototype and share instantly',
        tag: 'Tool',
      },
      {
        title: 'React Native Directory',
        url: 'https://reactnative.directory/',
        desc: 'Searchable catalog of every RN library — filter by platform',
        tag: 'Tool',
      },
      {
        title: 'r/reactnative',
        url: 'https://www.reddit.com/r/reactnative/',
        desc: 'Active community — questions, showcases, job posts',
        tag: 'Community',
      },
      {
        title: 'Infinite Red Blog',
        url: 'https://shift.infinite.red/',
        desc: 'Deep dives on RN architecture, performance, and best practices',
        tag: 'Blog',
      },
    ],
  },
];

export default function HomeScreen() {
  const { theme, toggle, isDark } = useTheme();
  const insets = useSafeAreaInsets();

  const renderItem = ({ item, index }: { item: Lesson; index: number }) => (
    <View style={[styles.cardWrapper, index % 2 === 0 ? styles.cardLeft : styles.cardRight]}>
      <LessonCard lesson={item} />
    </View>
  );

  const openUrl = (url: string) => {
    Linking.openURL(url);
  };

  const ListHeader = () => (
    <View style={styles.listHeader}>
      {/* ── Project Structure ── */}
      <View style={[styles.structureContainer, { backgroundColor: theme.surface, borderColor: theme.border }]}>
        <Text style={[styles.structureTitle, { color: theme.primary }]}>
          Project Structure
        </Text>
        <Text style={[styles.structureDesc, { color: theme.textSecondary }]}>
          Understanding how the project is organized helps you navigate and learn faster. Here's what each folder and file does:
        </Text>
        <View style={[styles.treeContainer, { backgroundColor: theme.background }]}>
          {DIRECTORY_TREE.map((item, i) => {
            const isFolder = item.name.endsWith('/') || item.name.includes('...');
            return (
              <View key={i} style={[styles.treeRow, { paddingLeft: 12 + item.indent * 20 }]}>
                <Text style={[styles.treeName, { color: isFolder ? theme.primary : theme.text }]}>
                  {item.indent > 0 ? (isFolder ? '📁 ' : '📄 ') : '📦 '}
                  {item.name}
                </Text>
                <Text style={[styles.treeDesc, { color: theme.textTertiary }]} numberOfLines={1}>
                  {item.desc}
                </Text>
              </View>
            );
          })}
        </View>

        {/* Key concepts */}
        <View style={[styles.conceptBox, { backgroundColor: theme.primary + '10', borderColor: theme.primary + '30' }]}>
          <Text style={[styles.conceptTitle, { color: theme.text }]}>
            Key Architecture Concepts
          </Text>
          <Text style={[styles.conceptItem, { color: theme.textSecondary }]}>
            <Text style={{ fontWeight: '700', color: theme.primary }}>app/ = routes </Text>
            — Every file in app/ becomes a screen automatically. This is file-based routing (like Next.js).
          </Text>
          <Text style={[styles.conceptItem, { color: theme.textSecondary }]}>
            <Text style={{ fontWeight: '700', color: theme.primary }}>_layout.tsx = wrappers </Text>
            — Layout files wrap child routes with navigation (Stack, Tabs) and providers (Theme).
          </Text>
          <Text style={[styles.conceptItem, { color: theme.textSecondary }]}>
            <Text style={{ fontWeight: '700', color: theme.primary }}>components/ = reusable UI </Text>
            — Shared pieces used across multiple lessons. Import with @/components/Name.
          </Text>
          <Text style={[styles.conceptItem, { color: theme.textSecondary }]}>
            <Text style={{ fontWeight: '700', color: theme.primary }}>hooks/ = reusable logic </Text>
            — Custom hooks extract stateful patterns so multiple components can share behavior.
          </Text>
          <Text style={[styles.conceptItem, { color: theme.textSecondary }]}>
            <Text style={{ fontWeight: '700', color: theme.primary }}>context/ = shared state </Text>
            — Context providers wrap the app and share state (theme) without prop drilling.
          </Text>
          <Text style={[styles.conceptItem, { color: theme.textSecondary }]}>
            <Text style={{ fontWeight: '700', color: theme.primary }}>@/ = path alias </Text>
            — The @ symbol maps to the project root, so @/hooks/useFetch means ./hooks/useFetch.
          </Text>
        </View>
      </View>

      {/* ── Lessons heading ── */}
      <Text style={[styles.sectionHeading, { color: theme.text }]}>
        Lessons
      </Text>
      <Text style={[styles.sectionSubheading, { color: theme.textSecondary }]}>
        Tap any card to open the lesson. Each has interactive demos + detailed explanations.
      </Text>
    </View>
  );

  const ListFooter = () => (
    <View style={styles.listFooter}>
      <Text style={[styles.sectionHeading, { color: theme.text }]}>
        Learning Resources
      </Text>
      <Text style={[styles.sectionSubheading, { color: theme.textSecondary }]}>
        Keep going after these lessons — the best resources to deepen your React Native skills.
      </Text>

      {RESOURCES.map((group) => (
        <View key={group.section} style={styles.resourceGroup}>
          <Text style={[styles.resourceGroupTitle, { color: theme.primary }]}>
            {group.section}
          </Text>
          {group.items.map((item) => (
            <Pressable
              key={item.title}
              onPress={() => openUrl(item.url)}
              style={({ pressed }) => [
                styles.resourceCard,
                {
                  backgroundColor: pressed ? theme.primary + '10' : theme.surface,
                  borderColor: theme.border,
                },
              ]}
            >
              <View style={styles.resourceHeader}>
                <Text style={[styles.resourceTitle, { color: theme.text }]} numberOfLines={1}>
                  {item.title}
                </Text>
                <View style={[styles.resourceTag, { backgroundColor: theme.primary + '18' }]}>
                  <Text style={[styles.resourceTagText, { color: theme.primary }]}>
                    {item.tag}
                  </Text>
                </View>
              </View>
              <Text style={[styles.resourceDesc, { color: theme.textSecondary }]} numberOfLines={2}>
                {item.desc}
              </Text>
              <Text style={[styles.resourceUrl, { color: theme.textTertiary }]} numberOfLines={1}>
                {item.url.replace('https://', '').replace('www.', '')}
              </Text>
            </Pressable>
          ))}
        </View>
      ))}

      {/* ── Learning Path ── */}
      <View style={[styles.pathContainer, { backgroundColor: theme.surface, borderColor: theme.border }]}>
        <Text style={[styles.pathTitle, { color: theme.primary }]}>
          Suggested Learning Path
        </Text>
        {[
          { step: '1', label: 'Finish all 16 lessons here', detail: 'Build muscle memory with the interactive demos' },
          { step: '2', label: 'Build a small app from scratch', detail: 'Todo app, notes app, or weather app — something simple but complete' },
          { step: '3', label: 'Add navigation + state management', detail: 'Multi-screen app with Expo Router + Zustand or Context' },
          { step: '4', label: 'Learn Reanimated + Gesture Handler', detail: 'Smooth animations and gestures — this is what makes apps feel native' },
          { step: '5', label: 'Build your portfolio app', detail: 'A real project you can show — use everything you\'ve learned' },
          { step: '6', label: 'Publish to App Store / Play Store', detail: 'Use EAS Build (Expo) — the final step to becoming a mobile developer' },
        ].map((item) => (
          <View key={item.step} style={styles.pathStep}>
            <View style={[styles.pathBadge, { backgroundColor: theme.primary }]}>
              <Text style={styles.pathBadgeText}>{item.step}</Text>
            </View>
            <View style={styles.pathContent}>
              <Text style={[styles.pathLabel, { color: theme.text }]}>{item.label}</Text>
              <Text style={[styles.pathDetail, { color: theme.textTertiary }]}>{item.detail}</Text>
            </View>
          </View>
        ))}
      </View>

      <Text style={[styles.footer, { color: theme.textTertiary }]}>
        Built with Expo SDK 57 + React Native 0.86 + TypeScript
      </Text>
    </View>
  );

  return (
    <View style={[styles.container, { backgroundColor: theme.background, paddingTop: insets.top }]}>
      <View style={styles.header}>
        <View>
          <Text style={[styles.title, { color: theme.text }]}>RN Essentials</Text>
          <Text style={[styles.subtitle, { color: theme.textSecondary }]}>
            {lessons.length} interactive lessons
          </Text>
        </View>
        <Text onPress={toggle} style={styles.themeToggle}>
          {isDark ? '☀️' : '🌙'}
        </Text>
      </View>

      <FlatList
        data={lessons}
        renderItem={renderItem}
        keyExtractor={(item) => item.id}
        numColumns={2}
        contentContainerStyle={styles.grid}
        showsVerticalScrollIndicator={false}
        columnWrapperStyle={styles.row}
        ListHeaderComponent={ListHeader}
        ListFooterComponent={ListFooter}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingHorizontal: 20,
    paddingTop: 16,
    paddingBottom: 12,
  },
  title: {
    fontSize: 28,
    fontWeight: '800',
  },
  subtitle: {
    fontSize: 14,
    marginTop: 2,
  },
  themeToggle: {
    fontSize: 28,
    padding: 8,
  },
  grid: {
    paddingHorizontal: 12,
    paddingBottom: 32,
  },
  row: {
    gap: 12,
    marginBottom: 12,
  },
  cardWrapper: {
    flex: 1,
  },
  cardLeft: {
    paddingLeft: 8,
  },
  cardRight: {
    paddingRight: 8,
  },
  listHeader: {
    paddingHorizontal: 8,
    marginBottom: 8,
  },
  structureContainer: {
    borderWidth: 1,
    borderRadius: 14,
    padding: 16,
    marginBottom: 20,
  },
  structureTitle: {
    fontSize: 20,
    fontWeight: '800',
    marginBottom: 6,
  },
  structureDesc: {
    fontSize: 13,
    lineHeight: 19,
    marginBottom: 12,
  },
  treeContainer: {
    borderRadius: 10,
    paddingVertical: 8,
    paddingRight: 12,
    marginBottom: 12,
  },
  treeRow: {
    paddingVertical: 3,
  },
  treeName: {
    fontFamily: 'monospace',
    fontSize: 12,
    fontWeight: '600',
  },
  treeDesc: {
    fontSize: 11,
    marginTop: 1,
    paddingLeft: 20,
  },
  conceptBox: {
    borderWidth: 1,
    borderRadius: 10,
    padding: 14,
    gap: 8,
  },
  conceptTitle: {
    fontSize: 14,
    fontWeight: '700',
    marginBottom: 2,
  },
  conceptItem: {
    fontSize: 13,
    lineHeight: 19,
  },
  sectionHeading: {
    fontSize: 20,
    fontWeight: '800',
    marginBottom: 4,
  },
  sectionSubheading: {
    fontSize: 13,
    lineHeight: 18,
    marginBottom: 12,
  },
  listFooter: {
    paddingHorizontal: 8,
    paddingTop: 20,
  },
  resourceGroup: {
    marginBottom: 20,
  },
  resourceGroupTitle: {
    fontSize: 16,
    fontWeight: '700',
    marginBottom: 8,
  },
  resourceCard: {
    borderWidth: 1,
    borderRadius: 10,
    padding: 12,
    marginBottom: 8,
  },
  resourceHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 4,
  },
  resourceTitle: {
    fontSize: 14,
    fontWeight: '700',
    flex: 1,
  },
  resourceTag: {
    paddingHorizontal: 8,
    paddingVertical: 2,
    borderRadius: 6,
    marginLeft: 8,
  },
  resourceTagText: {
    fontSize: 10,
    fontWeight: '700',
    textTransform: 'uppercase',
    letterSpacing: 0.5,
  },
  resourceDesc: {
    fontSize: 12,
    lineHeight: 17,
    marginBottom: 4,
  },
  resourceUrl: {
    fontSize: 11,
    fontFamily: 'monospace',
  },
  pathContainer: {
    borderWidth: 1,
    borderRadius: 14,
    padding: 16,
    marginBottom: 20,
  },
  pathTitle: {
    fontSize: 16,
    fontWeight: '700',
    marginBottom: 12,
  },
  pathStep: {
    flexDirection: 'row',
    marginBottom: 12,
    gap: 12,
  },
  pathBadge: {
    width: 28,
    height: 28,
    borderRadius: 14,
    justifyContent: 'center',
    alignItems: 'center',
  },
  pathBadgeText: {
    color: '#FFF',
    fontWeight: '800',
    fontSize: 13,
  },
  pathContent: {
    flex: 1,
  },
  pathLabel: {
    fontSize: 14,
    fontWeight: '600',
  },
  pathDetail: {
    fontSize: 12,
    lineHeight: 17,
    marginTop: 2,
  },
  footer: {
    textAlign: 'center',
    fontSize: 12,
    paddingVertical: 20,
  },
});
