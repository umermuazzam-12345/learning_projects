import { useState, useEffect } from 'react';
import { View, Text, TextInput, Pressable, FlatList, Alert, StyleSheet } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { Stack } from 'expo-router';
import { LessonScreen } from '@/components/LessonScreen';
import { Section } from '@/components/Section';
import { DemoBox } from '@/components/DemoBox';
import { useTheme } from '@/context/ThemeContext';
import { InfoBox } from '@/components/InfoBox';

interface Note {
  id: string;
  text: string;
  timestamp: number;
}

const NOTES_KEY = '@rn_essentials_notes';
const PREFS_KEY = '@rn_essentials_prefs';

export default function StorageLesson() {
  const { theme } = useTheme();

  // ── Notes (array storage)
  const [notes, setNotes] = useState<Note[]>([]);
  const [newNote, setNewNote] = useState('');

  // ── Preferences (object storage)
  const [username, setUsername] = useState('');
  const [savedUsername, setSavedUsername] = useState<string | null>(null);
  const [fontSize, setFontSize] = useState(16);

  useEffect(() => {
    loadNotes();
    loadPrefs();
  }, []);

  const loadNotes = async () => {
    try {
      const json = await AsyncStorage.getItem(NOTES_KEY);
      if (json) setNotes(JSON.parse(json));
    } catch (e) {
      console.error('Failed to load notes:', e);
    }
  };

  const saveNote = async () => {
    if (!newNote.trim()) return;
    const note: Note = { id: String(Date.now()), text: newNote.trim(), timestamp: Date.now() };
    const updated = [note, ...notes];
    try {
      await AsyncStorage.setItem(NOTES_KEY, JSON.stringify(updated));
      setNotes(updated);
      setNewNote('');
    } catch (e) {
      Alert.alert('Error', 'Failed to save note');
    }
  };

  const deleteNote = async (id: string) => {
    const updated = notes.filter((n) => n.id !== id);
    try {
      await AsyncStorage.setItem(NOTES_KEY, JSON.stringify(updated));
      setNotes(updated);
    } catch (e) {
      Alert.alert('Error', 'Failed to delete note');
    }
  };

  const clearAllNotes = async () => {
    Alert.alert('Clear All', 'Delete all notes?', [
      { text: 'Cancel', style: 'cancel' },
      {
        text: 'Delete',
        style: 'destructive',
        onPress: async () => {
          await AsyncStorage.removeItem(NOTES_KEY);
          setNotes([]);
        },
      },
    ]);
  };

  const loadPrefs = async () => {
    try {
      const json = await AsyncStorage.getItem(PREFS_KEY);
      if (json) {
        const prefs = JSON.parse(json);
        setSavedUsername(prefs.username ?? null);
        setFontSize(prefs.fontSize ?? 16);
      }
    } catch (e) {
      console.error('Failed to load prefs:', e);
    }
  };

  const savePrefs = async () => {
    try {
      await AsyncStorage.setItem(
        PREFS_KEY,
        JSON.stringify({ username: username || savedUsername, fontSize })
      );
      setSavedUsername(username || savedUsername);
      Alert.alert('Saved', 'Preferences persisted to AsyncStorage');
    } catch (e) {
      Alert.alert('Error', 'Failed to save preferences');
    }
  };

  return (
    <>
      <Stack.Screen options={{ title: '09 · Local Storage' }} />
      <LessonScreen>
        {/* ── AsyncStorage API ── */}
        <Section
          title="AsyncStorage API"
          description="Key-value storage for React Native. Async, persistent, and string-only (JSON.stringify for objects)."
        >
          <InfoBox
            variant="analogy"
            title="Web Analogy"
            items={[
              'AsyncStorage is React Native\'s equivalent of localStorage',
              'Same key-value concept, but every operation returns a Promise (async/await required)',
              'In the browser: localStorage.setItem("key", "value") is synchronous',
              'In RN: await AsyncStorage.setItem("key", "value") is asynchronous',
              'This is because mobile storage may involve disk I/O that shouldn\'t block the UI thread',
            ]}
          />

          <InfoBox
            title="How AsyncStorage Works"
            items={[
              'Stores data as key-value pairs (both must be strings)',
              'Data persists across app restarts -- survives closing and reopening the app',
              'Backed by SQLite on iOS and SharedPreferences/SQLite on Android',
              'Global to your app -- any component can read/write any key',
              'Unencrypted -- stored as plain text on the device filesystem',
            ]}
          />

          <DemoBox>
            <Text style={[styles.codeBlock, { color: theme.text, backgroundColor: theme.primaryLight }]}>
              {`// Store a value
await AsyncStorage.setItem('key', 'value');

// Read a value (returns string | null)
const value = await AsyncStorage.getItem('key');

// Store an object
await AsyncStorage.setItem('user',
  JSON.stringify({ name: 'John' })
);

// Delete a key
await AsyncStorage.removeItem('key');

// Clear everything
await AsyncStorage.clear();

// Get all keys
const keys = await AsyncStorage.getAllKeys();`}
            </Text>
          </DemoBox>

          <InfoBox
            variant="warning"
            title="Strings Only!"
            items={[
              'AsyncStorage can ONLY store strings -- no numbers, booleans, or objects directly',
              'To store an object: JSON.stringify(obj) before setItem',
              'To read an object: JSON.parse(result) after getItem',
              'getItem returns string | null -- always check for null before parsing',
              'Forgetting JSON.stringify is the #1 AsyncStorage bug -- you\'ll store "[object Object]"',
            ]}
          />
        </Section>

        {/* ── Notes CRUD ── */}
        <Section
          title="CRUD with AsyncStorage"
          description="A complete notes app — create, read, and delete notes that persist across app restarts."
        >
          <InfoBox
            title="CRUD Pattern"
            items={[
              'Create: setItem with a new key, or update an array and setItem the whole thing',
              'Read: getItem + JSON.parse on mount (useEffect with empty deps)',
              'Update: read current data, modify it, setItem the updated version',
              'Delete: removeItem for a single key, or filter an array and re-save',
              'Unlike a database, there are no queries -- you read/write entire values by key',
            ]}
          />

          <DemoBox label={`${notes.length} notes saved`}>
            <View style={styles.addRow}>
              <TextInput
                style={[styles.input, { color: theme.text, borderColor: theme.border, backgroundColor: theme.surface }]}
                placeholder="Write a note..."
                placeholderTextColor={theme.textTertiary}
                value={newNote}
                onChangeText={setNewNote}
                onSubmitEditing={saveNote}
              />
              <Pressable onPress={saveNote} style={[styles.saveBtn, { backgroundColor: theme.primary }]}>
                <Text style={styles.saveBtnText}>Save</Text>
              </Pressable>
            </View>

            {notes.length === 0 ? (
              <Text style={[styles.emptyText, { color: theme.textTertiary }]}>
                No notes yet — add one above
              </Text>
            ) : (
              <FlatList
                data={notes}
                scrollEnabled={false}
                keyExtractor={(item) => item.id}
                renderItem={({ item }) => (
                  <View style={[styles.noteRow, { borderBottomColor: theme.border }]}>
                    <View style={styles.noteContent}>
                      <Text style={[styles.noteText, { color: theme.text }]}>{item.text}</Text>
                      <Text style={[styles.noteTime, { color: theme.textTertiary }]}>
                        {new Date(item.timestamp).toLocaleTimeString()}
                      </Text>
                    </View>
                    <Pressable onPress={() => deleteNote(item.id)}>
                      <Text style={{ color: theme.error, fontWeight: '600' }}>Delete</Text>
                    </Pressable>
                  </View>
                )}
              />
            )}

            {notes.length > 0 && (
              <Pressable onPress={clearAllNotes} style={[styles.clearBtn, { borderColor: theme.error }]}>
                <Text style={{ color: theme.error, fontWeight: '600' }}>Clear All Notes</Text>
              </Pressable>
            )}
          </DemoBox>
        </Section>

        {/* ── Preferences ── */}
        <Section
          title="User Preferences"
          description="Store settings as a JSON object. Load on mount, save on change."
        >
          <DemoBox label="Settings">
            <Text style={[styles.fieldLabel, { color: theme.text }]}>Username</Text>
            <TextInput
              style={[styles.input, { color: theme.text, borderColor: theme.border, backgroundColor: theme.surface }]}
              placeholder={savedUsername ?? 'Enter username...'}
              placeholderTextColor={theme.textTertiary}
              value={username}
              onChangeText={setUsername}
            />
            {savedUsername && (
              <Text style={[styles.savedHint, { color: theme.success }]}>
                Saved: {savedUsername}
              </Text>
            )}

            <Text style={[styles.fieldLabel, { color: theme.text, marginTop: 12 }]}>
              Font Size: {fontSize}
            </Text>
            <View style={styles.sizeRow}>
              {[12, 14, 16, 18, 20].map((size) => (
                <Pressable
                  key={size}
                  onPress={() => setFontSize(size)}
                  style={[
                    styles.sizeBtn,
                    {
                      backgroundColor: fontSize === size ? theme.primary : theme.primaryLight,
                    },
                  ]}
                >
                  <Text
                    style={{
                      color: fontSize === size ? '#FFF' : theme.primary,
                      fontWeight: '600',
                    }}
                  >
                    {size}
                  </Text>
                </Pressable>
              ))}
            </View>

            <Text style={[{ fontSize, color: theme.textSecondary, marginTop: 8 }]}>
              Preview text at size {fontSize}px
            </Text>

            <Pressable onPress={savePrefs} style={[styles.savePrefsBtn, { backgroundColor: theme.primary }]}>
              <Text style={styles.saveBtnText}>Save Preferences</Text>
            </Pressable>
          </DemoBox>
        </Section>

        {/* ── When to Use What ── */}
        <Section
          title="When to Use What"
          description="AsyncStorage isn't the only storage option. Pick the right tool for the job."
        >
          <InfoBox
            title="AsyncStorage vs Other Options"
            items={[
              'AsyncStorage: small key-value data (settings, tokens, cached UI state)',
              'SecureStore (expo-secure-store): sensitive data like auth tokens, passwords, API keys -- encrypted!',
              'SQLite (expo-sqlite): large structured data with queries, relations, and indexing',
              'MMKV (react-native-mmkv): high-performance key-value, 30x faster than AsyncStorage',
              'File System (expo-file-system): large files like images, downloads, or documents',
            ]}
          />

          <InfoBox
            variant="warning"
            title="Security Warning"
            items={[
              'AsyncStorage is NOT encrypted -- data is stored as plain text on the device',
              'Never store passwords, credit card numbers, or auth tokens in AsyncStorage',
              'Use expo-secure-store for anything sensitive -- it uses Keychain (iOS) and Keystore (Android)',
              'A rooted/jailbroken device can read AsyncStorage data directly from the filesystem',
            ]}
          />

          <InfoBox
            variant="tip"
            title="Batch Operations"
            items={[
              'multiGet(["key1", "key2"]) reads multiple keys in one call -- faster than multiple getItem calls',
              'multiSet([["key1", "val1"], ["key2", "val2"]]) writes multiple keys atomically',
              'multiRemove(["key1", "key2"]) deletes multiple keys at once',
              'getAllKeys() returns every key -- useful for debugging or building a cache-clear feature',
              'clear() wipes everything -- use with caution, there is no undo',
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
  addRow: {
    flexDirection: 'row',
    gap: 8,
    marginBottom: 12,
  },
  input: {
    flex: 1,
    borderWidth: 1,
    borderRadius: 8,
    paddingHorizontal: 12,
    paddingVertical: 10,
    fontSize: 14,
  },
  saveBtn: {
    paddingHorizontal: 16,
    borderRadius: 8,
    justifyContent: 'center',
  },
  saveBtnText: {
    color: '#FFF',
    fontWeight: '600',
  },
  emptyText: {
    textAlign: 'center',
    paddingVertical: 20,
  },
  noteRow: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: 10,
    borderBottomWidth: 1,
  },
  noteContent: { flex: 1 },
  noteText: {
    fontSize: 14,
  },
  noteTime: {
    fontSize: 11,
    marginTop: 2,
  },
  clearBtn: {
    paddingVertical: 10,
    borderRadius: 8,
    borderWidth: 1,
    alignItems: 'center',
    marginTop: 10,
  },
  fieldLabel: {
    fontSize: 14,
    fontWeight: '600',
    marginBottom: 6,
  },
  savedHint: {
    fontSize: 12,
    marginTop: 4,
  },
  sizeRow: {
    flexDirection: 'row',
    gap: 8,
  },
  sizeBtn: {
    flex: 1,
    paddingVertical: 10,
    borderRadius: 8,
    alignItems: 'center',
  },
  savePrefsBtn: {
    paddingVertical: 14,
    borderRadius: 10,
    alignItems: 'center',
    marginTop: 16,
  },
});
