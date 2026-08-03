import { useState } from 'react';
import {
  View,
  Text,
  Image,
  ScrollView,
  Pressable,
  Switch,
  ActivityIndicator,
  ImageBackground,
  StyleSheet,
  Alert,
} from 'react-native';
import { Stack } from 'expo-router';
import { LessonScreen } from '@/components/LessonScreen';
import { Section } from '@/components/Section';
import { DemoBox } from '@/components/DemoBox';
import { useTheme } from '@/context/ThemeContext';
import { InfoBox } from '@/components/InfoBox';

export default function CoreComponentsLesson() {
  const { theme } = useTheme();
  const [switchValue, setSwitchValue] = useState(false);
  const [pressCount, setPressCount] = useState(0);
  const [loading, setLoading] = useState(false);

  const simulateLoading = () => {
    setLoading(true);
    setTimeout(() => setLoading(false), 2000);
  };

  return (
    <>
      <Stack.Screen options={{ title: '01 · Core Components' }} />
      <LessonScreen>
        {/* ── View ── */}
        <Section
          title="View"
          description="The fundamental building block — equivalent to <div> in web. All layout uses View."
        >
          <InfoBox
            title="What is View?"
            items={[
              'The most fundamental building block in React Native',
              'Every screen you build is a tree of nested Views',
              'Supports flexbox layout, styling, touch handling, and accessibility',
              'Unlike web divs, Views are flex containers by default (flexDirection: column)',
            ]}
          />
          <InfoBox
            variant="analogy"
            title="Web Analogy"
            items={[
              'View = <div> -- a generic container for layout',
              'But View defaults to flexDirection: "column", not "row" like CSS',
              'No block/inline distinction -- everything is a flex item',
            ]}
          />
          <DemoBox label="Nested Views with Flex">
            <View style={[styles.viewDemo, { borderColor: theme.primary }]}>
              <View style={[styles.viewChild, { backgroundColor: theme.primary }]}>
                <Text style={styles.viewChildText}>flex: 1</Text>
              </View>
              <View style={[styles.viewChild, { backgroundColor: theme.secondary, flex: 2 }]}>
                <Text style={styles.viewChildText}>flex: 2</Text>
              </View>
              <View style={[styles.viewChild, { backgroundColor: theme.info }]}>
                <Text style={styles.viewChildText}>flex: 1</Text>
              </View>
            </View>
          </DemoBox>
        </Section>

        {/* ── Text ── */}
        <Section
          title="Text"
          description="All text must be wrapped in <Text>. Supports nesting for inline styles."
        >
          <InfoBox
            variant="warning"
            title="Critical Rule"
            items={[
              'ALL text must be inside a <Text> component -- no exceptions',
              'Bare strings outside <Text> will crash your app immediately',
              'This is the #1 gotcha for web developers new to React Native',
            ]}
          />
          <InfoBox
            variant="analogy"
            title="Web Analogy"
            items={[
              'Text = <span> or <p> -- the only way to render text',
              'Nested <Text> = inline styling, like <span> inside <p>',
              'numberOfLines + ellipsizeMode = CSS text-overflow: ellipsis + line-clamp',
              'Unlike web, you cannot put text directly inside a View',
            ]}
          />
          <DemoBox label="Text Variants">
            <Text style={[styles.heading, { color: theme.text }]}>Heading Text</Text>
            <Text style={[styles.body, { color: theme.textSecondary }]}>
              Body text with{' '}
              <Text style={{ fontWeight: '700', color: theme.primary }}>bold inline</Text>
              {' '}and{' '}
              <Text style={{ fontStyle: 'italic', color: theme.secondary }}>italic inline</Text>
              {' '}styling via nested Text.
            </Text>
            <Text style={{ color: theme.textTertiary }} numberOfLines={2} ellipsizeMode="tail">
              This text is clamped to 2 lines using numberOfLines prop. When the text content
              exceeds the specified number of lines, it gets truncated with an ellipsis at the end
              so it doesnt overflow the container.
            </Text>
            <Text style={{ color: theme.text }} selectable>
              This text is selectable — long press to copy it.
            </Text>
          </DemoBox>
        </Section>

        {/* ── Image ── */}
        <Section
          title="Image"
          description="Displays images from network, local assets, or base64. Always set dimensions for network images."
        >
          <InfoBox
            title="How Image Differs from Web"
            items={[
              'Network images MUST have explicit width and height -- they have no intrinsic size',
              'Local images (require("./photo.png")) get dimensions automatically',
              'source uses an object { uri: "..." } for network, require() for local',
              'No <img> tag equivalent -- Image is a self-closing component',
            ]}
          />
          <InfoBox
            variant="tip"
            title="resizeMode Explained"
            items={[
              'cover -- fills the frame, may crop edges (like CSS object-fit: cover)',
              'contain -- fits entirely inside, may leave empty space (like object-fit: contain)',
              'stretch -- distorts to fill exactly (like object-fit: fill)',
              'center -- centers without resizing, may overflow or leave space',
            ]}
          />
          <DemoBox label="Network & Resize Modes">
            <View style={styles.imageRow}>
              <View style={styles.imageItem}>
                <Image
                  source={{ uri: 'https://picsum.photos/200' }}
                  style={styles.image}
                  resizeMode="cover"
                />
                <Text style={[styles.imageLabel, { color: theme.textSecondary }]}>cover</Text>
              </View>
              <View style={styles.imageItem}>
                <Image
                  source={{ uri: 'https://picsum.photos/200' }}
                  style={styles.image}
                  resizeMode="contain"
                />
                <Text style={[styles.imageLabel, { color: theme.textSecondary }]}>contain</Text>
              </View>
              <View style={styles.imageItem}>
                <Image
                  source={{ uri: 'https://picsum.photos/200' }}
                  style={[styles.image, { borderRadius: 40 }]}
                  resizeMode="cover"
                />
                <Text style={[styles.imageLabel, { color: theme.textSecondary }]}>avatar</Text>
              </View>
            </View>
          </DemoBox>
        </Section>

        {/* ── ImageBackground ── */}
        <Section
          title="ImageBackground"
          description="A View that renders an image behind its children — great for hero sections."
        >
          <InfoBox
            variant="analogy"
            title="Web Analogy"
            items={[
              'ImageBackground = a div with background-image in CSS',
              'Unlike Image, it can have child components rendered on top',
              'Use imageStyle to style the background image (e.g., borderRadius)',
              'Perfect for hero banners, card backgrounds, and splash screens',
            ]}
          />
          <DemoBox label="Text Over Image">
            <ImageBackground
              source={{ uri: 'https://picsum.photos/600/200' }}
              style={styles.imageBg}
              imageStyle={{ borderRadius: 12 }}
            >
              <View style={styles.imageBgOverlay}>
                <Text style={styles.imageBgText}>Hero Title</Text>
                <Text style={styles.imageBgSubtext}>With ImageBackground</Text>
              </View>
            </ImageBackground>
          </DemoBox>
        </Section>

        {/* ── ScrollView ── */}
        <Section
          title="ScrollView"
          description="Wraps content in a scrollable container. Horizontal prop enables horizontal scrolling."
        >
          <InfoBox
            title="When to Use ScrollView"
            items={[
              'Renders ALL children at once -- fine for small, bounded content',
              'Use for screens with a few sections, forms, or settings pages',
              'Supports both vertical (default) and horizontal scrolling',
              'For long dynamic lists (50+ items), use FlatList instead (covered in Lesson 03)',
            ]}
          />
          <InfoBox
            variant="warning"
            title="Common Mistake"
            items={[
              'Never use ScrollView for long lists of data -- it renders everything at once',
              'With 1000 items, ScrollView creates 1000 components = terrible performance',
              'FlatList virtualizes rendering (only renders visible items)',
            ]}
          />
          <DemoBox label="Horizontal ScrollView">
            <ScrollView horizontal showsHorizontalScrollIndicator={false}>
              {Array.from({ length: 8 }, (_, i) => (
                <View
                  key={i}
                  style={[styles.scrollCard, { backgroundColor: theme.primaryLight }]}
                >
                  <Text style={[styles.scrollCardText, { color: theme.primary }]}>
                    Card {i + 1}
                  </Text>
                </View>
              ))}
            </ScrollView>
          </DemoBox>
        </Section>

        {/* ── Pressable ── */}
        <Section
          title="Pressable"
          description="The modern way to handle touch. Provides pressed state for visual feedback. Replaces TouchableOpacity."
        >
          <InfoBox
            title="Why Pressable?"
            items={[
              'The modern, recommended way to handle all touch interactions',
              'Replaces TouchableOpacity, TouchableHighlight, and TouchableWithoutFeedback',
              'Provides a pressed state via render prop for custom visual feedback',
              'Supports onPress, onLongPress, onPressIn, onPressOut, and hitSlop',
            ]}
          />
          <InfoBox
            variant="analogy"
            title="Web Analogy"
            items={[
              'Pressable = <button> with onClick, but far more flexible',
              'style={({ pressed }) => ...} = CSS :active pseudo-class, but as a function',
              'hitSlop expands the tappable area -- no web equivalent (closest: padding)',
              'onLongPress = contextmenu event on web, but much more common on mobile',
            ]}
          />
          <DemoBox label="Press Interactions">
            <Pressable
              onPress={() => setPressCount((c) => c + 1)}
              onLongPress={() => Alert.alert('Long Press!', 'You held the button')}
              style={({ pressed }) => [
                styles.pressable,
                {
                  backgroundColor: pressed ? theme.primary : theme.primaryLight,
                  transform: [{ scale: pressed ? 0.96 : 1 }],
                },
              ]}
            >
              {({ pressed }) => (
                <Text style={[styles.pressableText, { color: pressed ? '#FFF' : theme.primary }]}>
                  Tapped {pressCount} times · Long press me!
                </Text>
              )}
            </Pressable>
          </DemoBox>
        </Section>

        {/* ── Switch ── */}
        <Section
          title="Switch"
          description="A boolean toggle input. Use trackColor and thumbColor for customization."
        >
          <InfoBox
            variant="analogy"
            title="Web Analogy"
            items={[
              'Switch = <input type="checkbox"> but with a native toggle appearance',
              'Controlled with value + onValueChange (like checked + onChange on web)',
              'trackColor customizes the background track (the sliding channel)',
              'thumbColor customizes the circular knob',
            ]}
          />
          <DemoBox label="Controlled Switch">
            <View style={styles.switchRow}>
              <Text style={{ color: theme.text, fontSize: 16 }}>
                Notifications: {switchValue ? 'ON' : 'OFF'}
              </Text>
              <Switch
                value={switchValue}
                onValueChange={setSwitchValue}
                trackColor={{ false: theme.border, true: theme.primary }}
                thumbColor={switchValue ? '#FFF' : theme.textTertiary}
              />
            </View>
          </DemoBox>
        </Section>

        {/* ── ActivityIndicator ── */}
        <Section
          title="ActivityIndicator"
          description="A spinning loading indicator. Use with loading states while fetching data."
        >
          <InfoBox
            title="Loading State Pattern"
            items={[
              'Use ActivityIndicator as a placeholder while data is loading',
              'Common pattern: swap button text with a spinner during async operations',
              'Accepts size ("small" or "large") and color props',
              'No web equivalent -- on web you would use a CSS spinner or SVG animation',
            ]}
          />
          <InfoBox
            variant="tip"
            title="Pro Tip"
            items={[
              'Place ActivityIndicator inside your button to prevent layout shifts',
              'Match the spinner color to the surrounding context (white on dark buttons)',
              'Combine with disabled state to prevent double-taps during loading',
            ]}
          />
          <DemoBox label="Loading States">
            <Pressable
              onPress={simulateLoading}
              style={[styles.loadButton, { backgroundColor: theme.primary }]}
            >
              {loading ? (
                <ActivityIndicator color="#FFF" />
              ) : (
                <Text style={styles.loadButtonText}>Simulate Loading</Text>
              )}
            </Pressable>
            <View style={styles.indicatorRow}>
              <ActivityIndicator size="small" color={theme.primary} />
              <ActivityIndicator size="large" color={theme.secondary} />
              <ActivityIndicator size="large" color={theme.success} />
            </View>
          </DemoBox>
        </Section>
      </LessonScreen>
    </>
  );
}

const styles = StyleSheet.create({
  viewDemo: {
    flexDirection: 'row',
    height: 60,
    borderRadius: 8,
    overflow: 'hidden',
    borderWidth: 1,
  },
  viewChild: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  viewChildText: {
    color: '#FFF',
    fontWeight: '600',
    fontSize: 13,
  },
  heading: {
    fontSize: 22,
    fontWeight: '700',
    marginBottom: 4,
  },
  body: {
    fontSize: 15,
    lineHeight: 22,
    marginBottom: 8,
  },
  imageRow: {
    flexDirection: 'row',
    gap: 12,
  },
  imageItem: {
    flex: 1,
    alignItems: 'center',
  },
  image: {
    width: 80,
    height: 80,
    borderRadius: 8,
    backgroundColor: '#E5E7EB',
  },
  imageLabel: {
    fontSize: 12,
    marginTop: 4,
  },
  imageBg: {
    height: 140,
    justifyContent: 'flex-end',
  },
  imageBgOverlay: {
    backgroundColor: 'rgba(0,0,0,0.5)',
    padding: 16,
    borderBottomLeftRadius: 12,
    borderBottomRightRadius: 12,
  },
  imageBgText: {
    color: '#FFF',
    fontSize: 20,
    fontWeight: '700',
  },
  imageBgSubtext: {
    color: 'rgba(255,255,255,0.8)',
    fontSize: 13,
  },
  scrollCard: {
    width: 100,
    height: 70,
    borderRadius: 12,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 10,
  },
  scrollCardText: {
    fontWeight: '600',
  },
  pressable: {
    paddingVertical: 14,
    borderRadius: 10,
    alignItems: 'center',
  },
  pressableText: {
    fontWeight: '600',
    fontSize: 15,
  },
  switchRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  loadButton: {
    paddingVertical: 14,
    borderRadius: 10,
    alignItems: 'center',
  },
  loadButtonText: {
    color: '#FFF',
    fontWeight: '600',
    fontSize: 15,
  },
  indicatorRow: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    alignItems: 'center',
    paddingVertical: 8,
  },
});
