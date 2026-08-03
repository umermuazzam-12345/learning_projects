import { useState } from 'react';
import { View, Text, Pressable, StyleSheet, useWindowDimensions } from 'react-native';
import { Stack } from 'expo-router';
import { LessonScreen } from '@/components/LessonScreen';
import { Section } from '@/components/Section';
import { DemoBox } from '@/components/DemoBox';
import { useTheme } from '@/context/ThemeContext';
import { InfoBox } from '@/components/InfoBox';

const FLEX_DIRECTIONS = ['row', 'column', 'row-reverse', 'column-reverse'] as const;
const JUSTIFY_OPTIONS = ['flex-start', 'center', 'flex-end', 'space-between', 'space-around', 'space-evenly'] as const;
const ALIGN_OPTIONS = ['flex-start', 'center', 'flex-end', 'stretch', 'baseline'] as const;

function FlexBox({ color, label }: { color: string; label: string }) {
  return (
    <View style={[styles.flexItem, { backgroundColor: color }]}>
      <Text style={styles.flexItemText}>{label}</Text>
    </View>
  );
}

export default function StylingFlexboxLesson() {
  const { theme } = useTheme();
  const { width } = useWindowDimensions();
  const [directionIdx, setDirectionIdx] = useState(0);
  const [justifyIdx, setJustifyIdx] = useState(0);
  const [alignIdx, setAlignIdx] = useState(0);

  const direction = FLEX_DIRECTIONS[directionIdx];
  const justify = JUSTIFY_OPTIONS[justifyIdx];
  const align = ALIGN_OPTIONS[alignIdx];

  const cycle = (setter: (fn: (i: number) => number) => void, max: number) =>
    setter((i) => (i + 1) % max);

  return (
    <>
      <Stack.Screen options={{ title: '02 · Styling & Flexbox' }} />
      <LessonScreen>
        {/* ── Styling Basics ── */}
        <Section
          title="Styling in React Native"
          description="How styles work differently from CSS on the web."
        >
          <InfoBox
            title="StyleSheet.create vs Inline Styles"
            items={[
              'StyleSheet.create() validates styles at creation time and sends them over the bridge once',
              'Inline styles (style={{ ... }}) create a new object every render',
              'For static styles, always use StyleSheet.create for performance',
              'Dynamic styles (based on state/props) must be inline -- merge with array syntax: style={[styles.box, { color }]}',
            ]}
          />
          <InfoBox
            variant="analogy"
            title="Web Analogy"
            items={[
              'StyleSheet.create = CSS modules or styled-components (static, named, reusable)',
              'Inline styles = inline style attribute on HTML elements',
              'No CSS files, no class names, no cascade, no inheritance (except Text within Text)',
              'All values are camelCase (backgroundColor, not background-color)',
              'Numeric values are density-independent pixels (dp), not px/rem/em',
            ]}
          />
        </Section>

        {/* ── Flexbox Playground ── */}
        <Section
          title="Flexbox Playground"
          description="Tap the buttons to cycle through flexbox properties and see their effect live."
        >
          <InfoBox
            variant="warning"
            title="Key Difference from CSS Flexbox"
            items={[
              'flexDirection defaults to "column" (not "row" like CSS!)',
              'This means children stack vertically by default in RN',
              'alignItems defaults to "stretch" (same as CSS)',
              'All Views are flex containers automatically -- no display: flex needed',
            ]}
          />
          <DemoBox label="Interactive Layout">
            <View
              style={[
                styles.flexContainer,
                {
                  flexDirection: direction,
                  justifyContent: justify,
                  alignItems: align,
                  borderColor: theme.border,
                },
              ]}
            >
              <FlexBox color={theme.primary} label="A" />
              <FlexBox color={theme.secondary} label="B" />
              <FlexBox color={theme.info} label="C" />
            </View>
            <View style={styles.controls}>
              <Pressable
                onPress={() => cycle(setDirectionIdx, FLEX_DIRECTIONS.length)}
                style={[styles.controlBtn, { backgroundColor: theme.primaryLight }]}
              >
                <Text style={[styles.controlLabel, { color: theme.textTertiary }]}>direction</Text>
                <Text style={[styles.controlValue, { color: theme.primary }]}>{direction}</Text>
              </Pressable>
              <Pressable
                onPress={() => cycle(setJustifyIdx, JUSTIFY_OPTIONS.length)}
                style={[styles.controlBtn, { backgroundColor: theme.primaryLight }]}
              >
                <Text style={[styles.controlLabel, { color: theme.textTertiary }]}>justify</Text>
                <Text style={[styles.controlValue, { color: theme.primary }]}>{justify}</Text>
              </Pressable>
              <Pressable
                onPress={() => cycle(setAlignIdx, ALIGN_OPTIONS.length)}
                style={[styles.controlBtn, { backgroundColor: theme.primaryLight }]}
              >
                <Text style={[styles.controlLabel, { color: theme.textTertiary }]}>align</Text>
                <Text style={[styles.controlValue, { color: theme.primary }]}>{align}</Text>
              </Pressable>
            </View>
          </DemoBox>
        </Section>

        {/* ── Flex Property ── */}
        <Section
          title="flex Property"
          description="flex: N assigns proportional space. flex: 0 means fixed size."
        >
          <InfoBox
            title="How flex Works"
            items={[
              'flex: 1 means "take up all remaining space in the parent"',
              'When multiple children have flex, they share space proportionally',
              'flex: 2 gets twice the space of flex: 1 (like fr units in CSS Grid)',
              'flex: 0 (default) means "use only the space my content needs"',
            ]}
          />
          <InfoBox
            variant="tip"
            title="The Most Common Pattern"
            items={[
              'flex: 1 on a container = fill the entire screen (used on almost every screen root)',
              'Without flex: 1 on your outermost View, content may collapse to zero height',
              'Combine flex: 1 with justifyContent/alignItems to center content on screen',
            ]}
          />
          <DemoBox label="Proportional Sizing">
            <View style={styles.flexRow}>
              <View style={[styles.flexGrow, { flex: 1, backgroundColor: theme.primary }]}>
                <Text style={styles.flexGrowText}>1</Text>
              </View>
              <View style={[styles.flexGrow, { flex: 2, backgroundColor: theme.secondary }]}>
                <Text style={styles.flexGrowText}>2</Text>
              </View>
              <View style={[styles.flexGrow, { flex: 1, backgroundColor: theme.info }]}>
                <Text style={styles.flexGrowText}>1</Text>
              </View>
            </View>
            <View style={styles.flexRow}>
              <View style={[styles.flexGrow, { flex: 3, backgroundColor: theme.success }]}>
                <Text style={styles.flexGrowText}>3</Text>
              </View>
              <View style={[styles.flexGrow, { flex: 1, backgroundColor: theme.warning }]}>
                <Text style={styles.flexGrowText}>1</Text>
              </View>
            </View>
          </DemoBox>
        </Section>

        {/* ── Gap ── */}
        <Section
          title="Gap"
          description="gap, rowGap, and columnGap add consistent spacing between children — cleaner than margin."
        >
          <InfoBox
            variant="analogy"
            title="Web Analogy"
            items={[
              'Identical to CSS gap property in Flexbox/Grid',
              'gap applies uniform spacing between all children',
              'rowGap and columnGap let you control each axis independently',
              'Much cleaner than adding marginRight to every child except the last',
            ]}
          />
          <DemoBox label="Gap vs No Gap">
            <Text style={[styles.miniLabel, { color: theme.textTertiary }]}>gap: 8</Text>
            <View style={[styles.gapRow, { gap: 8 }]}>
              {[1, 2, 3, 4].map((n) => (
                <View key={n} style={[styles.gapBox, { backgroundColor: theme.primary }]} />
              ))}
            </View>
            <Text style={[styles.miniLabel, { color: theme.textTertiary, marginTop: 8 }]}>
              gap: 0
            </Text>
            <View style={[styles.gapRow, { gap: 0 }]}>
              {[1, 2, 3, 4].map((n) => (
                <View key={n} style={[styles.gapBox, { backgroundColor: theme.secondary }]} />
              ))}
            </View>
          </DemoBox>
        </Section>

        {/* ── flexWrap ── */}
        <Section
          title="flexWrap"
          description="flexWrap: 'wrap' lets items flow to the next line when they exceed the container width."
        >
          <InfoBox
            variant="analogy"
            title="Web Analogy"
            items={[
              'Same as CSS flex-wrap: wrap -- items flow to the next row when space runs out',
              'Default is "nowrap" (same as CSS) -- children overflow or shrink',
              'Combine with gap for evenly spaced tag/chip layouts',
              'Great for tag lists, filter chips, and dynamic badge layouts',
            ]}
          />
          <DemoBox label="Wrapping Tags">
            <View style={styles.wrapContainer}>
              {['React Native', 'TypeScript', 'Expo', 'Flexbox', 'iOS', 'Android', 'Metro', 'Hermes'].map(
                (tag) => (
                  <View key={tag} style={[styles.tag, { backgroundColor: theme.primaryLight }]}>
                    <Text style={[styles.tagText, { color: theme.primary }]}>{tag}</Text>
                  </View>
                )
              )}
            </View>
          </DemoBox>
        </Section>

        {/* ── Shadows ── */}
        <Section
          title="Shadows & Elevation"
          description="iOS uses shadow* properties, Android uses elevation. Apply both for cross-platform."
        >
          <InfoBox
            variant="warning"
            title="Platform Difference"
            items={[
              'iOS: uses shadowColor, shadowOffset, shadowOpacity, shadowRadius (like CSS box-shadow)',
              'Android: uses elevation (a single number) -- shadows are always black',
              'You must set BOTH for cross-platform shadows',
              'Android elevation also affects z-order (higher elevation = on top)',
            ]}
          />
          <InfoBox
            variant="tip"
            title="Pro Tip"
            items={[
              'On iOS, shadow requires a backgroundColor on the component (transparent = no shadow)',
              'For more control on Android, consider using react-native-shadow-2 library',
              'Use Platform.select() to apply platform-specific shadow values if needed',
            ]}
          />
          <DemoBox label="Shadow Levels">
            <View style={styles.shadowRow}>
              {[2, 6, 12].map((level) => (
                <View
                  key={level}
                  style={[
                    styles.shadowBox,
                    {
                      backgroundColor: theme.surface,
                      shadowColor: '#000',
                      shadowOffset: { width: 0, height: level / 2 },
                      shadowOpacity: 0.1 + level * 0.02,
                      shadowRadius: level,
                      elevation: level,
                    },
                  ]}
                >
                  <Text style={[styles.shadowText, { color: theme.text }]}>E: {level}</Text>
                </View>
              ))}
            </View>
          </DemoBox>
        </Section>

        {/* ── Responsive with Dimensions ── */}
        <Section
          title="Responsive Sizing"
          description="useWindowDimensions hook gives reactive width/height. Percentage strings also work."
        >
          <InfoBox
            title="Responsive Approaches"
            items={[
              'Percentage strings ("50%") work for width/height relative to parent',
              'useWindowDimensions() hook re-renders on rotation or resize',
              'Dimensions.get("window") is a one-time read (does NOT update on rotation)',
              'flex is usually preferred over percentage for fluid layouts',
            ]}
          />
          <DemoBox label={`Screen: ${Math.round(width)}px wide`}>
            <View style={styles.responsiveRow}>
              <View style={[styles.responsiveBox, { width: '30%', backgroundColor: theme.primary }]}>
                <Text style={styles.responsiveText}>30%</Text>
              </View>
              <View style={[styles.responsiveBox, { width: '50%', backgroundColor: theme.secondary }]}>
                <Text style={styles.responsiveText}>50%</Text>
              </View>
              <View style={[styles.responsiveBox, { width: '20%', backgroundColor: theme.info }]}>
                <Text style={styles.responsiveText}>20%</Text>
              </View>
            </View>
          </DemoBox>
        </Section>

        {/* ── Absolute Positioning ── */}
        <Section
          title="Position: absolute"
          description="Like CSS absolute positioning — position relative to the nearest positioned ancestor."
        >
          <InfoBox
            variant="analogy"
            title="Web Analogy"
            items={[
              'Works like CSS position: absolute -- positions relative to the parent',
              'Key difference: the parent does NOT need position: "relative" (all Views act as containing blocks)',
              'Use top, right, bottom, left to offset from edges',
              'Common use cases: notification badges, floating action buttons, overlays',
            ]}
          />
          <DemoBox label="Badge on Avatar">
            <View style={styles.avatarContainer}>
              <View style={[styles.avatar, { backgroundColor: theme.primaryLight }]}>
                <Text style={{ fontSize: 30 }}>👤</Text>
              </View>
              <View style={[styles.badge, { backgroundColor: theme.success }]}>
                <Text style={styles.badgeText}>3</Text>
              </View>
            </View>
          </DemoBox>
        </Section>
      </LessonScreen>
    </>
  );
}

const styles = StyleSheet.create({
  flexContainer: {
    height: 160,
    borderWidth: 1,
    borderRadius: 8,
    borderStyle: 'dashed',
    padding: 8,
  },
  flexItem: {
    width: 40,
    height: 40,
    borderRadius: 8,
    justifyContent: 'center',
    alignItems: 'center',
  },
  flexItemText: {
    color: '#FFF',
    fontWeight: '700',
    fontSize: 16,
  },
  controls: {
    flexDirection: 'row',
    gap: 8,
    marginTop: 12,
  },
  controlBtn: {
    flex: 1,
    paddingVertical: 8,
    paddingHorizontal: 6,
    borderRadius: 8,
    alignItems: 'center',
  },
  controlLabel: {
    fontSize: 10,
    textTransform: 'uppercase',
  },
  controlValue: {
    fontSize: 11,
    fontWeight: '700',
    marginTop: 2,
  },
  flexRow: {
    flexDirection: 'row',
    height: 44,
    borderRadius: 8,
    overflow: 'hidden',
    marginBottom: 8,
  },
  flexGrow: {
    justifyContent: 'center',
    alignItems: 'center',
  },
  flexGrowText: {
    color: '#FFF',
    fontWeight: '700',
  },
  miniLabel: {
    fontSize: 12,
    marginBottom: 4,
  },
  gapRow: {
    flexDirection: 'row',
  },
  gapBox: {
    flex: 1,
    height: 36,
    borderRadius: 6,
  },
  wrapContainer: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
  },
  tag: {
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 16,
  },
  tagText: {
    fontSize: 13,
    fontWeight: '600',
  },
  shadowRow: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    paddingVertical: 12,
  },
  shadowBox: {
    width: 80,
    height: 60,
    borderRadius: 12,
    justifyContent: 'center',
    alignItems: 'center',
  },
  shadowText: {
    fontWeight: '600',
    fontSize: 13,
  },
  responsiveRow: {
    flexDirection: 'row',
    height: 50,
    borderRadius: 8,
    overflow: 'hidden',
  },
  responsiveBox: {
    justifyContent: 'center',
    alignItems: 'center',
  },
  responsiveText: {
    color: '#FFF',
    fontWeight: '600',
    fontSize: 13,
  },
  avatarContainer: {
    alignSelf: 'center',
    position: 'relative',
  },
  avatar: {
    width: 72,
    height: 72,
    borderRadius: 36,
    justifyContent: 'center',
    alignItems: 'center',
  },
  badge: {
    position: 'absolute',
    top: -2,
    right: -2,
    width: 24,
    height: 24,
    borderRadius: 12,
    justifyContent: 'center',
    alignItems: 'center',
  },
  badgeText: {
    color: '#FFF',
    fontSize: 12,
    fontWeight: '700',
  },
});
