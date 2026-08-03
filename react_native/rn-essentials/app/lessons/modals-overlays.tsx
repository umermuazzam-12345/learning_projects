import { useState } from 'react';
import {
  View,
  Text,
  Modal,
  Pressable,
  Alert,
  StyleSheet,
  Animated,
  useWindowDimensions,
} from 'react-native';
import { Stack } from 'expo-router';
import { LessonScreen } from '@/components/LessonScreen';
import { Section } from '@/components/Section';
import { DemoBox } from '@/components/DemoBox';
import { InfoBox } from '@/components/InfoBox';
import { useTheme } from '@/context/ThemeContext';

export default function ModalsOverlaysLesson() {
  const { theme, isDark } = useTheme();
  const { height } = useWindowDimensions();

  // ── Basic Modal
  const [basicModalVisible, setBasicModalVisible] = useState(false);

  // ── Slide-up Modal
  const [slideModalVisible, setSlideModalVisible] = useState(false);

  // ── Fullscreen Modal
  const [fullModalVisible, setFullModalVisible] = useState(false);

  // ── Custom Bottom Sheet
  const [sheetVisible, setSheetVisible] = useState(false);

  return (
    <>
      <Stack.Screen options={{ title: '15 · Modals & Overlays' }} />
      <LessonScreen>
        {/* ── Alert ── */}
        <Section
          title="Alert"
          description="System-native alert dialog. Simple and reliable — use for confirmations and simple choices."
        >
          <DemoBox>
            <Pressable
              onPress={() => Alert.alert('Hello!', 'This is a basic alert.')}
              style={[styles.btn, { backgroundColor: theme.primary }]}
            >
              <Text style={styles.btnText}>Basic Alert</Text>
            </Pressable>
            <Pressable
              onPress={() =>
                Alert.alert('Delete Item?', 'This action cannot be undone.', [
                  { text: 'Cancel', style: 'cancel' },
                  { text: 'Delete', style: 'destructive', onPress: () => {} },
                ])
              }
              style={[styles.btn, { backgroundColor: theme.error }]}
            >
              <Text style={styles.btnText}>Confirm Alert</Text>
            </Pressable>
            <Pressable
              onPress={() =>
                Alert.alert('Choose', 'Pick an option:', [
                  { text: 'Option A', onPress: () => Alert.alert('Chose A') },
                  { text: 'Option B', onPress: () => Alert.alert('Chose B') },
                  { text: 'Cancel', style: 'cancel' },
                ])
              }
              style={[styles.btn, { backgroundColor: theme.info }]}
            >
              <Text style={styles.btnText}>3-Button Alert</Text>
            </Pressable>
          </DemoBox>
          <InfoBox
            title="Understanding Alert"
            items={[
              'Alert.alert() shows the NATIVE system dialog -- it looks different on iOS vs Android automatically',
              'iOS supports up to 3 buttons; Android supports any number of buttons',
              'Button styles: "default" (normal), "cancel" (bold on iOS), "destructive" (red on iOS)',
              'Alert is an imperative API (a function call), not a component you render in JSX',
            ]}
          />
          <InfoBox
            variant="analogy"
            title="Web Analogy"
            items={[
              'Alert.alert() is like window.confirm() or window.alert() on the web -- a system-native popup',
              'Just as confirm() lets the user choose OK/Cancel, Alert buttons have onPress callbacks for each choice',
              'The native look-and-feel means users trust it more for destructive actions like delete confirmations',
            ]}
          />
        </Section>

        {/* ── Basic Modal ── */}
        <Section
          title="Modal (Fade)"
          description="The built-in Modal component with fade animation. Covers the entire screen."
        >
          <DemoBox>
            <Pressable
              onPress={() => setBasicModalVisible(true)}
              style={[styles.btn, { backgroundColor: theme.primary }]}
            >
              <Text style={styles.btnText}>Open Fade Modal</Text>
            </Pressable>

            <Modal
              visible={basicModalVisible}
              animationType="fade"
              transparent
              onRequestClose={() => setBasicModalVisible(false)}
            >
              <Pressable
                style={styles.modalOverlay}
                onPress={() => setBasicModalVisible(false)}
              >
                <View
                  style={[styles.modalContent, { backgroundColor: theme.surface }]}
                  onStartShouldSetResponder={() => true}
                >
                  <Text style={[styles.modalTitle, { color: theme.text }]}>Fade Modal</Text>
                  <Text style={{ color: theme.textSecondary, lineHeight: 20 }}>
                    This modal fades in with a transparent backdrop. Tap outside or the button to close.
                  </Text>
                  <Pressable
                    onPress={() => setBasicModalVisible(false)}
                    style={[styles.modalBtn, { backgroundColor: theme.primary }]}
                  >
                    <Text style={styles.btnText}>Close</Text>
                  </Pressable>
                </View>
              </Pressable>
            </Modal>
          </DemoBox>
          <InfoBox
            title="How Modal Works"
            items={[
              'Modal is a full React Native component -- you control visibility with the visible prop',
              'transparent={true} lets you see the content behind the modal (add your own semi-transparent backdrop)',
              'onRequestClose is REQUIRED on Android -- it handles the hardware back button press',
              'The modal renders on top of everything else, like a new layer above your entire app',
            ]}
          />
        </Section>

        {/* ── Slide Modal ── */}
        <Section
          title="Modal (Slide)"
          description="animationType='slide' slides up from the bottom — the standard pattern for forms and pickers."
        >
          <DemoBox>
            <Pressable
              onPress={() => setSlideModalVisible(true)}
              style={[styles.btn, { backgroundColor: theme.secondary }]}
            >
              <Text style={styles.btnText}>Open Slide Modal</Text>
            </Pressable>

            <Modal
              visible={slideModalVisible}
              animationType="slide"
              transparent
              onRequestClose={() => setSlideModalVisible(false)}
            >
              <View style={styles.slideModalContainer}>
                <Pressable
                  style={styles.slideModalBackdrop}
                  onPress={() => setSlideModalVisible(false)}
                />
                <View style={[styles.slideModalContent, { backgroundColor: theme.surface }]}>
                  <View style={[styles.handle, { backgroundColor: theme.textTertiary }]} />
                  <Text style={[styles.modalTitle, { color: theme.text }]}>Slide Up Modal</Text>
                  <Text style={{ color: theme.textSecondary, lineHeight: 20 }}>
                    This slides up from the bottom. Great for action sheets, pickers, and forms.
                  </Text>
                  <View style={styles.slideActions}>
                    <Pressable
                      onPress={() => setSlideModalVisible(false)}
                      style={[styles.modalBtn, { backgroundColor: theme.primary, flex: 1 }]}
                    >
                      <Text style={styles.btnText}>Confirm</Text>
                    </Pressable>
                    <Pressable
                      onPress={() => setSlideModalVisible(false)}
                      style={[styles.modalBtn, { borderColor: theme.border, borderWidth: 1, flex: 1 }]}
                    >
                      <Text style={{ color: theme.textSecondary, fontWeight: '600' }}>Cancel</Text>
                    </Pressable>
                  </View>
                </View>
              </View>
            </Modal>
          </DemoBox>
          <InfoBox
            variant="tip"
            title="Animation Types Explained"
            items={[
              '"none" -- appears instantly, no transition (good for toggling already-visible content)',
              '"fade" -- fades in/out with opacity (good for centered dialogs and alerts)',
              '"slide" -- slides up from the bottom (standard for bottom sheets, pickers, forms)',
              'On iOS you also get presentationStyle: "pageSheet" for the native card-style modal',
            ]}
          />
        </Section>

        {/* ── Fullscreen Modal ── */}
        <Section
          title="Fullscreen Modal"
          description="Non-transparent modal that replaces the screen. Use for complex flows like photo editing."
        >
          <DemoBox>
            <Pressable
              onPress={() => setFullModalVisible(true)}
              style={[styles.btn, { backgroundColor: theme.info }]}
            >
              <Text style={styles.btnText}>Open Fullscreen</Text>
            </Pressable>

            <Modal
              visible={fullModalVisible}
              animationType="slide"
              onRequestClose={() => setFullModalVisible(false)}
            >
              <View style={[styles.fullModalContent, { backgroundColor: theme.background }]}>
                <View style={[styles.fullModalHeader, { borderBottomColor: theme.border }]}>
                  <Pressable onPress={() => setFullModalVisible(false)}>
                    <Text style={{ color: theme.primary, fontWeight: '600', fontSize: 16 }}>
                      Cancel
                    </Text>
                  </Pressable>
                  <Text style={[styles.fullModalTitle, { color: theme.text }]}>
                    Edit Profile
                  </Text>
                  <Pressable onPress={() => setFullModalVisible(false)}>
                    <Text style={{ color: theme.primary, fontWeight: '700', fontSize: 16 }}>
                      Save
                    </Text>
                  </Pressable>
                </View>
                <View style={styles.fullModalBody}>
                  <Text style={{ color: theme.textSecondary, fontSize: 16, textAlign: 'center' }}>
                    Full screen modal content goes here.{'\n\n'}
                    This pattern is used for complex forms,{'\n'}
                    photo editors, or multi-step flows.
                  </Text>
                </View>
              </View>
            </Modal>
          </DemoBox>
        </Section>

        {/* ── Custom Bottom Sheet ── */}
        <Section
          title="Custom Bottom Sheet"
          description="A Modal + transparent backdrop + positioned content = reusable bottom sheet."
        >
          <DemoBox>
            <Pressable
              onPress={() => setSheetVisible(true)}
              style={[styles.btn, { backgroundColor: theme.success }]}
            >
              <Text style={styles.btnText}>Open Bottom Sheet</Text>
            </Pressable>

            <Modal
              visible={sheetVisible}
              animationType="slide"
              transparent
              onRequestClose={() => setSheetVisible(false)}
            >
              <View style={styles.sheetContainer}>
                <Pressable
                  style={styles.sheetBackdrop}
                  onPress={() => setSheetVisible(false)}
                />
                <View style={[styles.sheetContent, { backgroundColor: theme.surface }]}>
                  <View style={[styles.handle, { backgroundColor: theme.textTertiary }]} />
                  <Text style={[styles.sheetTitle, { color: theme.text }]}>Actions</Text>
                  {['Share', 'Copy Link', 'Save to Bookmarks', 'Report'].map((action) => (
                    <Pressable
                      key={action}
                      onPress={() => setSheetVisible(false)}
                      style={[styles.sheetOption, { borderBottomColor: theme.border }]}
                    >
                      <Text style={{ color: theme.text, fontSize: 16 }}>{action}</Text>
                    </Pressable>
                  ))}
                  <Pressable
                    onPress={() => setSheetVisible(false)}
                    style={[styles.sheetCancel, { backgroundColor: theme.primaryLight }]}
                  >
                    <Text style={{ color: theme.primary, fontWeight: '600', fontSize: 16 }}>
                      Cancel
                    </Text>
                  </Pressable>
                </View>
              </View>
            </Modal>
          </DemoBox>
          <InfoBox
            title="Bottom Sheet Pattern"
            items={[
              'A bottom sheet is just a Modal + transparent backdrop + content positioned at the bottom with flex-end',
              'The drag handle (the small bar at top) signals to users they can swipe to dismiss',
              'For production apps, consider @gorhom/bottom-sheet -- it adds gesture-driven snapping and smooth animations',
              'Bottom sheets are the standard mobile pattern for action menus, filters, and pickers',
            ]}
          />
        </Section>

        {/* ── Key Props ── */}
        <Section title="Modal Props Reference">
          <DemoBox>
            {[
              ['visible', 'Boolean that controls visibility'],
              ['animationType', '"none" | "slide" | "fade"'],
              ['transparent', 'Render over content vs replace it'],
              ['onRequestClose', 'Android back button handler (required)'],
              ['presentationStyle', 'iOS only: fullScreen, pageSheet, formSheet'],
              ['statusBarTranslucent', 'Android: draw under status bar'],
            ].map(([prop, desc]) => (
              <View key={prop} style={[styles.propRow, { borderBottomColor: theme.border }]}>
                <Text style={[styles.propName, { color: theme.primary }]}>{prop}</Text>
                <Text style={[styles.propDesc, { color: theme.textSecondary }]}>{desc}</Text>
              </View>
            ))}
          </DemoBox>
          <InfoBox
            variant="tip"
            title="Alert vs Modal -- When to Use Each"
            items={[
              'Simple yes/no confirmation -> Alert (less code, native feel, accessible by default)',
              'Custom UI, forms, or complex content -> Modal (full control over layout and styling)',
              'Action menu with 3-5 options -> Bottom sheet Modal (the mobile-native pattern)',
              'Full-screen flow (edit profile, onboarding) -> Fullscreen Modal with non-transparent background',
            ]}
          />
          <InfoBox
            variant="warning"
            title="Common Mistakes"
            items={[
              'Forgetting onRequestClose on Android -- your modal will not close with the back button',
              'Using Alert for complex UI -- it only supports text and buttons, nothing custom',
              'Not adding a backdrop press handler -- users expect to tap outside a modal to dismiss it',
              'Nesting modals -- avoid this; use navigation or state to switch between different modal contents',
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
    marginBottom: 8,
  },
  btnText: {
    color: '#FFF',
    fontWeight: '600',
    fontSize: 15,
  },
  modalOverlay: {
    flex: 1,
    backgroundColor: 'rgba(0,0,0,0.5)',
    justifyContent: 'center',
    alignItems: 'center',
    padding: 20,
  },
  modalContent: {
    width: '100%',
    borderRadius: 16,
    padding: 24,
    gap: 12,
  },
  modalTitle: {
    fontSize: 20,
    fontWeight: '700',
  },
  modalBtn: {
    paddingVertical: 12,
    borderRadius: 10,
    alignItems: 'center',
    marginTop: 8,
  },
  slideModalContainer: {
    flex: 1,
    justifyContent: 'flex-end',
  },
  slideModalBackdrop: {
    flex: 1,
    backgroundColor: 'rgba(0,0,0,0.4)',
  },
  slideModalContent: {
    borderTopLeftRadius: 20,
    borderTopRightRadius: 20,
    padding: 20,
    paddingBottom: 40,
    gap: 12,
  },
  slideActions: {
    flexDirection: 'row',
    gap: 12,
    marginTop: 8,
  },
  handle: {
    width: 40,
    height: 4,
    borderRadius: 2,
    alignSelf: 'center',
    marginBottom: 8,
  },
  fullModalContent: {
    flex: 1,
  },
  fullModalHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 16,
    borderBottomWidth: 1,
  },
  fullModalTitle: {
    fontSize: 17,
    fontWeight: '700',
  },
  fullModalBody: {
    flex: 1,
    justifyContent: 'center',
    padding: 20,
  },
  sheetContainer: {
    flex: 1,
    justifyContent: 'flex-end',
  },
  sheetBackdrop: {
    flex: 1,
    backgroundColor: 'rgba(0,0,0,0.4)',
  },
  sheetContent: {
    borderTopLeftRadius: 20,
    borderTopRightRadius: 20,
    paddingTop: 12,
    paddingHorizontal: 16,
    paddingBottom: 34,
  },
  sheetTitle: {
    fontSize: 18,
    fontWeight: '700',
    textAlign: 'center',
    marginBottom: 8,
  },
  sheetOption: {
    paddingVertical: 16,
    borderBottomWidth: 1,
  },
  sheetCancel: {
    paddingVertical: 14,
    borderRadius: 10,
    alignItems: 'center',
    marginTop: 12,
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
