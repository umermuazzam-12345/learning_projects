import { useState, useCallback } from 'react';
import {
  View,
  Text,
  FlatList,
  SectionList,
  Pressable,
  RefreshControl,
  StyleSheet,
} from 'react-native';
import { Stack } from 'expo-router';
import { LessonScreen } from '@/components/LessonScreen';
import { Section } from '@/components/Section';
import { DemoBox } from '@/components/DemoBox';
import { useTheme } from '@/context/ThemeContext';
import { InfoBox } from '@/components/InfoBox';

interface Contact {
  id: string;
  name: string;
  role: string;
}

const CONTACTS: Contact[] = Array.from({ length: 30 }, (_, i) => ({
  id: String(i),
  name: `User ${i + 1}`,
  role: ['Developer', 'Designer', 'Manager', 'QA', 'DevOps'][i % 5],
}));

const SECTIONED_DATA = [
  { title: 'Frontend', data: ['React Native', 'Flutter', 'SwiftUI', 'Jetpack Compose'] },
  { title: 'Backend', data: ['Node.js', 'Django', 'Spring Boot', 'Laravel'] },
  { title: 'Database', data: ['PostgreSQL', 'MongoDB', 'Redis', 'SQLite'] },
];

const COLORS = ['#6366F1', '#8B5CF6', '#EC4899', '#F59E0B', '#10B981', '#3B82F6'];

export default function ListsLesson() {
  const { theme } = useTheme();
  const [refreshing, setRefreshing] = useState(false);
  const [items, setItems] = useState(CONTACTS.slice(0, 10));
  const [activeTab, setActiveTab] = useState<'flat' | 'section' | 'grid'>('flat');

  const onRefresh = useCallback(() => {
    setRefreshing(true);
    setTimeout(() => {
      setItems(CONTACTS.slice(0, 10));
      setRefreshing(false);
    }, 1500);
  }, []);

  const loadMore = useCallback(() => {
    if (items.length >= CONTACTS.length) return;
    setTimeout(() => {
      setItems((prev) => CONTACTS.slice(0, prev.length + 5));
    }, 500);
  }, [items.length]);

  const renderContact = useCallback(
    ({ item }: { item: Contact }) => (
      <View style={[styles.contactRow, { borderBottomColor: theme.border }]}>
        <View style={[styles.contactAvatar, { backgroundColor: COLORS[Number(item.id) % COLORS.length] }]}>
          <Text style={styles.contactInitial}>{item.name[0]}</Text>
        </View>
        <View style={styles.contactInfo}>
          <Text style={[styles.contactName, { color: theme.text }]}>{item.name}</Text>
          <Text style={[styles.contactRole, { color: theme.textSecondary }]}>{item.role}</Text>
        </View>
      </View>
    ),
    [theme]
  );

  return (
    <>
      <Stack.Screen options={{ title: '03 · Lists & Data' }} />
      <LessonScreen>
        {/* ── Overview ── */}
        <InfoBox
          title="FlatList vs ScrollView"
          items={[
            'ScrollView renders ALL children at once -- fine for small content (a form, a settings page)',
            'FlatList virtualizes rendering -- only mounts items visible on screen + a small buffer',
            'Rule of thumb: known, small list? ScrollView. Dynamic or large list? FlatList',
            'This is the same problem react-window/react-virtualized solve on the web',
          ]}
        />

        {/* ── Tab Switcher ── */}
        <View style={[styles.tabs, { backgroundColor: theme.surface, borderColor: theme.border }]}>
          {(['flat', 'section', 'grid'] as const).map((tab) => (
            <Pressable
              key={tab}
              onPress={() => setActiveTab(tab)}
              style={[
                styles.tab,
                activeTab === tab && { backgroundColor: theme.primary },
              ]}
            >
              <Text
                style={[
                  styles.tabText,
                  { color: activeTab === tab ? '#FFF' : theme.textSecondary },
                ]}
              >
                {tab === 'flat' ? 'FlatList' : tab === 'section' ? 'SectionList' : 'Grid'}
              </Text>
            </Pressable>
          ))}
        </View>

        {/* ── FlatList ── */}
        {activeTab === 'flat' && (
          <Section
            title="FlatList"
            description="Performant scrolling list that only renders visible items. Supports pull-to-refresh and infinite scroll."
          >
            <InfoBox
              title="How FlatList Works"
              items={[
                'Only renders items currently visible on screen (plus a buffer window)',
                'As you scroll, off-screen items are unmounted and new ones are mounted',
                'renderItem receives { item, index } and must return JSX for one row',
                'keyExtractor gives each item a unique string key (like key prop in .map())',
              ]}
            />
            <InfoBox
              variant="analogy"
              title="Web Analogy"
              items={[
                'FlatList = react-window or react-virtualized -- virtualizes a long list',
                'renderItem = the row component you pass to FixedSizeList on web',
                'Pull-to-refresh = swipe down gesture to reload (no native web equivalent)',
                'onEndReached = IntersectionObserver for infinite scroll on web',
              ]}
            />
            <DemoBox label={`Showing ${items.length} of ${CONTACTS.length} · Pull to refresh · Scroll to load`}>
              <FlatList
                data={items}
                renderItem={renderContact}
                keyExtractor={(item) => item.id}
                style={styles.list}
                refreshControl={
                  <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
                }
                onEndReached={loadMore}
                onEndReachedThreshold={0.5}
                ListFooterComponent={
                  items.length < CONTACTS.length ? (
                    <Text style={[styles.footer, { color: theme.textTertiary }]}>
                      Loading more...
                    </Text>
                  ) : (
                    <Text style={[styles.footer, { color: theme.success }]}>
                      All items loaded
                    </Text>
                  )
                }
                ListEmptyComponent={
                  <Text style={[styles.empty, { color: theme.textTertiary }]}>No items</Text>
                }
              />
            </DemoBox>
          </Section>
        )}

        {/* ── SectionList ── */}
        {activeTab === 'section' && (
          <Section
            title="SectionList"
            description="Like FlatList but with section headers. Great for grouped data like contacts or settings."
          >
            <InfoBox
              title="When to Use SectionList"
              items={[
                'Use when your data is naturally grouped (contacts by letter, settings by category)',
                'Data shape: array of { title, data: [...] } objects',
                'renderSectionHeader renders the group header (sticky by default)',
                'renderItem renders individual items within each section',
              ]}
            />
            <InfoBox
              variant="analogy"
              title="Web Analogy"
              items={[
                'Like rendering grouped data with .map() but with built-in sticky headers',
                'Similar to iOS UITableView with sections, or Android RecyclerView with headers',
                'Think: phone contacts app with A, B, C... letter headers',
              ]}
            />
            <DemoBox>
              <SectionList
                sections={SECTIONED_DATA}
                keyExtractor={(item, index) => item + index}
                style={styles.list}
                renderSectionHeader={({ section }) => (
                  <View style={[styles.sectionHeader, { backgroundColor: theme.primaryLight }]}>
                    <Text style={[styles.sectionTitle, { color: theme.primary }]}>
                      {section.title}
                    </Text>
                  </View>
                )}
                renderItem={({ item }) => (
                  <View style={[styles.sectionItem, { borderBottomColor: theme.border }]}>
                    <Text style={[styles.sectionItemText, { color: theme.text }]}>{item}</Text>
                  </View>
                )}
              />
            </DemoBox>
          </Section>
        )}

        {/* ── Grid ── */}
        {activeTab === 'grid' && (
          <Section
            title="Grid Layout"
            description="Use numColumns on FlatList to create a grid. columnWrapperStyle adds gap between columns."
          >
            <InfoBox
              variant="tip"
              title="Grid Tips"
              items={[
                'numColumns turns FlatList into a grid -- no separate Grid component needed',
                'columnWrapperStyle styles the row container (use it for gap between columns)',
                'contentContainerStyle styles the outer container (use it for gap between rows)',
                'numColumns cannot change dynamically -- use key prop to force a re-mount if needed',
              ]}
            />
            <DemoBox>
              <FlatList
                data={COLORS.concat(COLORS)}
                numColumns={3}
                keyExtractor={(_, i) => String(i)}
                columnWrapperStyle={styles.gridRow}
                contentContainerStyle={styles.gridContainer}
                scrollEnabled={false}
                renderItem={({ item, index }) => (
                  <View style={[styles.gridItem, { backgroundColor: item }]}>
                    <Text style={styles.gridItemText}>{index + 1}</Text>
                  </View>
                )}
              />
            </DemoBox>
          </Section>
        )}

        {/* ── Key Props ── */}
        <Section
          title="Key FlatList Props"
          description="Important props to know for production use."
        >
          <InfoBox
            variant="tip"
            title="Performance Props"
            items={[
              'windowSize (default 21) -- how many screens of content to keep mounted (lower = less memory)',
              'initialNumToRender -- items to render in the first batch (match visible count for fast first paint)',
              'getItemLayout -- skip async measurement for fixed-height rows (big perf win)',
              'maxToRenderPerBatch -- how many items to render per scroll frame (lower = smoother, slower)',
              'removeClippedSubviews -- unmount off-screen views from native hierarchy (Android perf win)',
            ]}
          />
          <InfoBox
            variant="warning"
            title="Common Mistakes"
            items={[
              'Inline functions in renderItem cause re-renders -- useCallback or extract the component',
              'Missing keyExtractor means RN falls back to array index (bad for reordering/deletion)',
              'Nesting FlatList inside ScrollView breaks virtualization -- use ListHeaderComponent instead',
              'Forgetting to set a fixed height/maxHeight on the FlatList container',
            ]}
          />
          <DemoBox>
            {[
              ['keyExtractor', 'Unique key for each item — prevents re-render issues'],
              ['renderItem', 'Function that returns the JSX for each item'],
              ['onEndReached', 'Called when scroll reaches the threshold — load more data'],
              ['refreshControl', 'Pull-to-refresh via RefreshControl component'],
              ['ListEmptyComponent', 'Shown when data array is empty'],
              ['ListHeaderComponent', 'Rendered above the list items'],
              ['ListFooterComponent', 'Rendered below the list items'],
              ['numColumns', 'Number of columns for grid layout'],
              ['getItemLayout', 'Skip measurement for fixed-height items (perf)'],
              ['initialNumToRender', 'How many items to render in the initial batch'],
            ].map(([prop, desc]) => (
              <View key={prop} style={[styles.propRow, { borderBottomColor: theme.border }]}>
                <Text style={[styles.propName, { color: theme.primary }]}>{prop}</Text>
                <Text style={[styles.propDesc, { color: theme.textSecondary }]}>{desc}</Text>
              </View>
            ))}
          </DemoBox>
        </Section>
      </LessonScreen>
    </>
  );
}

const styles = StyleSheet.create({
  tabs: {
    flexDirection: 'row',
    borderRadius: 10,
    borderWidth: 1,
    padding: 4,
    marginBottom: 20,
  },
  tab: {
    flex: 1,
    paddingVertical: 8,
    borderRadius: 8,
    alignItems: 'center',
  },
  tabText: {
    fontSize: 14,
    fontWeight: '600',
  },
  list: {
    maxHeight: 300,
  },
  contactRow: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: 10,
    borderBottomWidth: 1,
    gap: 12,
  },
  contactAvatar: {
    width: 40,
    height: 40,
    borderRadius: 20,
    justifyContent: 'center',
    alignItems: 'center',
  },
  contactInitial: {
    color: '#FFF',
    fontWeight: '700',
    fontSize: 16,
  },
  contactInfo: {
    flex: 1,
  },
  contactName: {
    fontSize: 15,
    fontWeight: '600',
  },
  contactRole: {
    fontSize: 13,
    marginTop: 2,
  },
  footer: {
    textAlign: 'center',
    paddingVertical: 16,
    fontSize: 13,
  },
  empty: {
    textAlign: 'center',
    paddingVertical: 32,
    fontSize: 15,
  },
  sectionHeader: {
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 6,
    marginTop: 8,
  },
  sectionTitle: {
    fontWeight: '700',
    fontSize: 14,
  },
  sectionItem: {
    paddingVertical: 10,
    paddingHorizontal: 12,
    borderBottomWidth: 1,
  },
  sectionItemText: {
    fontSize: 15,
  },
  gridContainer: {
    gap: 8,
  },
  gridRow: {
    gap: 8,
  },
  gridItem: {
    flex: 1,
    aspectRatio: 1,
    borderRadius: 12,
    justifyContent: 'center',
    alignItems: 'center',
  },
  gridItemText: {
    color: '#FFF',
    fontWeight: '700',
    fontSize: 18,
  },
  propRow: {
    paddingVertical: 8,
    borderBottomWidth: 1,
  },
  propName: {
    fontWeight: '700',
    fontSize: 14,
    fontFamily: 'monospace',
  },
  propDesc: {
    fontSize: 13,
    marginTop: 2,
  },
});
