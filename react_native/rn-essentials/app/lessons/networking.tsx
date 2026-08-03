import { useState } from 'react';
import {
  View,
  Text,
  Pressable,
  FlatList,
  Image,
  ActivityIndicator,
  StyleSheet,
} from 'react-native';
import { Stack } from 'expo-router';
import { LessonScreen } from '@/components/LessonScreen';
import { Section } from '@/components/Section';
import { DemoBox } from '@/components/DemoBox';
import { InfoBox } from '@/components/InfoBox';
import { useTheme } from '@/context/ThemeContext';
import { useFetch } from '@/hooks/useFetch';
import type { Post, User } from '@/types';

export default function NetworkingLesson() {
  const { theme } = useTheme();
  const [activeTab, setActiveTab] = useState<'auto' | 'manual' | 'post'>('auto');

  // Auto-fetch with custom hook
  const {
    data: users,
    loading: usersLoading,
    error: usersError,
    refetch: refetchUsers,
  } = useFetch<User[]>('https://jsonplaceholder.typicode.com/users');

  // Manual fetch
  const {
    data: posts,
    loading: postsLoading,
    error: postsError,
    refetch: fetchPosts,
  } = useFetch<Post[]>('https://jsonplaceholder.typicode.com/posts?_limit=5', false);

  // POST request
  const [postResult, setPostResult] = useState<string | null>(null);
  const [posting, setPosting] = useState(false);

  const createPost = async () => {
    setPosting(true);
    try {
      const response = await fetch('https://jsonplaceholder.typicode.com/posts', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          title: 'Hello from RN Essentials',
          body: 'This is a POST request demo',
          userId: 1,
        }),
      });
      const json = await response.json();
      setPostResult(JSON.stringify(json, null, 2));
    } catch (err) {
      setPostResult(`Error: ${err instanceof Error ? err.message : 'Unknown'}`);
    } finally {
      setPosting(false);
    }
  };

  return (
    <>
      <Stack.Screen options={{ title: '08 · Networking' }} />
      <LessonScreen>
        {/* ── Tab Switcher ── */}
        <View style={[styles.tabs, { backgroundColor: theme.surface, borderColor: theme.border }]}>
          {(['auto', 'manual', 'post'] as const).map((tab) => (
            <Pressable
              key={tab}
              onPress={() => setActiveTab(tab)}
              style={[styles.tab, activeTab === tab && { backgroundColor: theme.primary }]}
            >
              <Text style={[styles.tabText, { color: activeTab === tab ? '#FFF' : theme.textSecondary }]}>
                {tab === 'auto' ? 'Auto Fetch' : tab === 'manual' ? 'Manual' : 'POST'}
              </Text>
            </Pressable>
          ))}
        </View>

        <InfoBox
          variant="analogy"
          title="Fetch in React Native = Fetch on the Web"
          items={[
            'React Native includes the fetch API built in -- no axios or node-fetch needed',
            'Same syntax you already know: fetch(url).then(res => res.json())',
            'async/await works identically to browser JavaScript',
            'The only difference: no CORS issues since there\'s no browser sandbox',
          ]}
        />

        {/* ── Auto Fetch ── */}
        {activeTab === 'auto' && (
          <Section
            title="Auto Fetch with useFetch"
            description="The custom useFetch hook fetches data on mount and provides loading/error states plus a refetch function."
          >
            <DemoBox label="Users from JSONPlaceholder">
              {usersLoading && (
                <View style={styles.loadingContainer}>
                  <ActivityIndicator size="large" color={theme.primary} />
                  <Text style={[styles.loadingText, { color: theme.textSecondary }]}>
                    Loading users...
                  </Text>
                </View>
              )}
              {usersError && (
                <View style={[styles.errorBox, { backgroundColor: '#FEE2E2' }]}>
                  <Text style={styles.errorText}>Error: {usersError}</Text>
                  <Pressable onPress={refetchUsers} style={styles.retryBtn}>
                    <Text style={{ color: theme.error, fontWeight: '600' }}>Retry</Text>
                  </Pressable>
                </View>
              )}
              {users && (
                <FlatList
                  data={users.slice(0, 5)}
                  scrollEnabled={false}
                  keyExtractor={(item) => String(item.id)}
                  renderItem={({ item }) => (
                    <View style={[styles.userRow, { borderBottomColor: theme.border }]}>
                      <Image
                        source={{ uri: `https://i.pravatar.cc/80?u=${item.id}` }}
                        style={styles.userAvatar}
                      />
                      <View style={styles.userInfo}>
                        <Text style={[styles.userName, { color: theme.text }]}>{item.name}</Text>
                        <Text style={[styles.userEmail, { color: theme.textSecondary }]}>
                          {item.email}
                        </Text>
                      </View>
                    </View>
                  )}
                />
              )}
              <Pressable
                onPress={refetchUsers}
                style={[styles.refetchBtn, { borderColor: theme.primary }]}
              >
                <Text style={{ color: theme.primary, fontWeight: '600' }}>Refetch</Text>
              </Pressable>
            </DemoBox>
            <InfoBox
              title="The Loading / Error / Data Pattern"
              items={[
                'Every network request needs three states: loading, error, and data',
                'Start loading=true, then set either data or error, then loading=false',
                'Show ActivityIndicator while loading, error message + retry on failure, data on success',
                'This pattern is so common that custom hooks (like useFetch) encapsulate it',
              ]}
            />
            <InfoBox
              variant="tip"
              title="Custom Hooks for Data Fetching"
              items={[
                'useFetch extracts the loading/error/data boilerplate into a reusable hook',
                'Same idea as SWR or React Query on web -- but built from scratch here',
                'The hook handles: fetch call, loading state, error catching, and cleanup',
                'Pass immediate=false to defer the fetch until you call refetch() manually',
              ]}
            />
          </Section>
        )}

        {/* ── Manual Fetch ── */}
        {activeTab === 'manual' && (
          <Section
            title="Manual Fetch"
            description="Pass immediate=false to useFetch to control when the request fires."
          >
            <DemoBox label="Fetch on Demand">
              <Pressable
                onPress={fetchPosts}
                style={[styles.fetchBtn, { backgroundColor: theme.primary }]}
              >
                <Text style={styles.fetchBtnText}>
                  {postsLoading ? 'Loading...' : 'Fetch Posts'}
                </Text>
              </Pressable>
              {postsError && (
                <Text style={{ color: theme.error, marginTop: 8 }}>Error: {postsError}</Text>
              )}
              {posts && (
                <FlatList
                  data={posts}
                  scrollEnabled={false}
                  keyExtractor={(item) => String(item.id)}
                  renderItem={({ item }) => (
                    <View style={[styles.postRow, { borderBottomColor: theme.border }]}>
                      <Text style={[styles.postTitle, { color: theme.text }]}>{item.title}</Text>
                      <Text style={[styles.postBody, { color: theme.textSecondary }]} numberOfLines={2}>
                        {item.body}
                      </Text>
                    </View>
                  )}
                />
              )}
            </DemoBox>
            <InfoBox
              variant="tip"
              title="When to Defer Fetching"
              items={[
                'Auto-fetch (immediate=true): data the screen needs immediately -- user lists, config',
                'Manual fetch (immediate=false): user-triggered actions -- search, load more, refresh',
                'Think of it like: auto = useEffect on mount, manual = onClick handler',
                'The useFetch hook supports both by toggling the immediate parameter',
              ]}
            />
          </Section>
        )}

        {/* ── POST Request ── */}
        {activeTab === 'post' && (
          <Section
            title="POST Request"
            description="Send data to a server using fetch with method: 'POST' and a JSON body."
          >
            <DemoBox label="Create a Post">
              <Text style={[styles.codeBlock, { color: theme.text, backgroundColor: theme.primaryLight }]}>
                {`const response = await fetch(url, {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    title: 'Hello',
    body: 'World',
    userId: 1,
  }),
});`}
              </Text>
              <Pressable
                onPress={createPost}
                disabled={posting}
                style={[styles.fetchBtn, { backgroundColor: theme.primary, marginTop: 12, opacity: posting ? 0.6 : 1 }]}
              >
                {posting ? (
                  <ActivityIndicator color="#FFF" />
                ) : (
                  <Text style={styles.fetchBtnText}>Send POST Request</Text>
                )}
              </Pressable>
              {postResult && (
                <View style={[styles.resultBox, { backgroundColor: theme.primaryLight }]}>
                  <Text style={[styles.resultLabel, { color: theme.textTertiary }]}>Response:</Text>
                  <Text style={[styles.resultText, { color: theme.text }]}>{postResult}</Text>
                </View>
              )}
            </DemoBox>
            <InfoBox
              title="POST Request Anatomy"
              items={[
                'method: "POST" tells the server you\'re sending data, not requesting it',
                'headers: "Content-Type: application/json" tells the server the body format',
                'body: JSON.stringify() converts your JS object to a JSON string',
                'Always check response.ok or response.status -- fetch does NOT throw on 4xx/5xx errors',
              ]}
            />
          </Section>
        )}

        {/* ── Best Practices ── */}
        <Section title="Networking Best Practices">
          <DemoBox>
            {[
              ['AbortController', 'Cancel requests on unmount to prevent setState on unmounted component'],
              ['Loading States', 'Always show a loading indicator — never leave the user guessing'],
              ['Error Handling', 'Catch errors and show a retry button, not just console.error'],
              ['Custom Hooks', 'Extract fetch logic into reusable hooks like useFetch'],
              ['Type Safety', 'Always type your API responses — useFetch<User[]>(url)'],
              ['Base URL', 'Use environment variables for API base URL, not hardcoded strings'],
            ].map(([title, desc]) => (
              <View key={title} style={[styles.tipRow, { borderBottomColor: theme.border }]}>
                <Text style={[styles.tipTitle, { color: theme.primary }]}>{title}</Text>
                <Text style={[styles.tipDesc, { color: theme.textSecondary }]}>{desc}</Text>
              </View>
            ))}
          </DemoBox>
          <InfoBox
            variant="warning"
            title="The Unmounted Component Problem"
            items={[
              'If a fetch completes after the user navigates away, setState runs on an unmounted component',
              'This causes warnings and potential memory leaks',
              'Fix: use AbortController to cancel the request when the component unmounts',
              'The pattern: const controller = new AbortController(); fetch(url, { signal: controller.signal })',
              'In cleanup: return () => controller.abort(); -- same API as on the web',
            ]}
          />
          <InfoBox
            variant="tip"
            title="Error Handling Checklist"
            items={[
              'Wrap every fetch in try/catch -- network can fail at any time on mobile',
              'Check response.ok: fetch resolves on 404/500, it only rejects on network failure',
              'Show a user-friendly error message with a Retry button, not just console.error',
              'Consider offline state: NetInfo from @react-native-community tells you if there\'s connectivity',
            ]}
          />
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
  loadingContainer: {
    alignItems: 'center',
    paddingVertical: 24,
    gap: 8,
  },
  loadingText: {
    fontSize: 14,
  },
  errorBox: {
    padding: 12,
    borderRadius: 8,
    gap: 8,
  },
  errorText: {
    color: '#DC2626',
    fontWeight: '600',
  },
  retryBtn: {
    alignSelf: 'flex-start',
  },
  userRow: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: 10,
    borderBottomWidth: 1,
    gap: 12,
  },
  userAvatar: {
    width: 40,
    height: 40,
    borderRadius: 20,
    backgroundColor: '#E5E7EB',
  },
  userInfo: { flex: 1 },
  userName: {
    fontSize: 15,
    fontWeight: '600',
  },
  userEmail: {
    fontSize: 13,
    marginTop: 2,
  },
  refetchBtn: {
    paddingVertical: 10,
    borderRadius: 8,
    borderWidth: 1,
    alignItems: 'center',
    marginTop: 10,
  },
  fetchBtn: {
    paddingVertical: 14,
    borderRadius: 10,
    alignItems: 'center',
  },
  fetchBtnText: {
    color: '#FFF',
    fontWeight: '600',
    fontSize: 15,
  },
  postRow: {
    paddingVertical: 10,
    borderBottomWidth: 1,
  },
  postTitle: {
    fontSize: 14,
    fontWeight: '600',
  },
  postBody: {
    fontSize: 13,
    marginTop: 4,
  },
  codeBlock: {
    fontFamily: 'monospace',
    fontSize: 13,
    lineHeight: 20,
    padding: 12,
    borderRadius: 8,
  },
  resultBox: {
    padding: 12,
    borderRadius: 8,
    marginTop: 8,
  },
  resultLabel: {
    fontSize: 11,
    fontWeight: '600',
    textTransform: 'uppercase',
    marginBottom: 4,
  },
  resultText: {
    fontFamily: 'monospace',
    fontSize: 12,
    lineHeight: 18,
  },
  tipRow: {
    paddingVertical: 8,
    borderBottomWidth: 1,
  },
  tipTitle: {
    fontWeight: '700',
    fontSize: 14,
  },
  tipDesc: {
    fontSize: 13,
    marginTop: 2,
  },
});
