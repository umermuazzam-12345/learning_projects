import { useRef, useState } from 'react';
import { View, Text, Pressable, Animated, Easing, StyleSheet } from 'react-native';
import { Stack } from 'expo-router';
import { LessonScreen } from '@/components/LessonScreen';
import { Section } from '@/components/Section';
import { DemoBox } from '@/components/DemoBox';
import { useTheme } from '@/context/ThemeContext';
import { InfoBox } from '@/components/InfoBox';

export default function AnimationsLesson() {
  const { theme } = useTheme();

  // ── Fade animation
  const fadeAnim = useRef(new Animated.Value(1)).current;
  const [faded, setFaded] = useState(false);

  const toggleFade = () => {
    Animated.timing(fadeAnim, {
      toValue: faded ? 1 : 0,
      duration: 500,
      useNativeDriver: true,
    }).start();
    setFaded(!faded);
  };

  // ── Spring animation
  const springAnim = useRef(new Animated.Value(1)).current;

  const bounceIn = () => {
    springAnim.setValue(0.3);
    Animated.spring(springAnim, {
      toValue: 1,
      friction: 3,
      tension: 100,
      useNativeDriver: true,
    }).start();
  };

  // ── Slide animation
  const slideAnim = useRef(new Animated.Value(-200)).current;
  const [slid, setSlid] = useState(false);

  const toggleSlide = () => {
    Animated.timing(slideAnim, {
      toValue: slid ? -200 : 0,
      duration: 400,
      easing: Easing.out(Easing.cubic),
      useNativeDriver: true,
    }).start();
    setSlid(!slid);
  };

  // ── Rotation with interpolation
  const rotateAnim = useRef(new Animated.Value(0)).current;

  const spin = () => {
    rotateAnim.setValue(0);
    Animated.timing(rotateAnim, {
      toValue: 1,
      duration: 800,
      easing: Easing.out(Easing.cubic),
      useNativeDriver: true,
    }).start();
  };

  const rotation = rotateAnim.interpolate({
    inputRange: [0, 1],
    outputRange: ['0deg', '360deg'],
  });

  // ── Color interpolation (non-native driver)
  const colorAnim = useRef(new Animated.Value(0)).current;
  const [colorPhase, setColorPhase] = useState(0);

  const animateColor = () => {
    const next = (colorPhase + 1) % 3;
    Animated.timing(colorAnim, {
      toValue: next,
      duration: 600,
      useNativeDriver: false,
    }).start();
    setColorPhase(next);
  };

  const bgColor = colorAnim.interpolate({
    inputRange: [0, 1, 2],
    outputRange: [theme.primary, theme.secondary, theme.success],
  });

  // ── Sequence + Parallel
  const seqAnim = useRef(new Animated.Value(0)).current;
  const seqScale = useRef(new Animated.Value(1)).current;

  const runSequence = () => {
    seqAnim.setValue(0);
    seqScale.setValue(1);
    Animated.sequence([
      Animated.timing(seqAnim, { toValue: 1, duration: 300, useNativeDriver: true }),
      Animated.spring(seqScale, { toValue: 1.3, friction: 3, useNativeDriver: true }),
      Animated.spring(seqScale, { toValue: 1, friction: 5, useNativeDriver: true }),
      Animated.timing(seqAnim, { toValue: 0, duration: 300, useNativeDriver: true }),
    ]).start();
  };

  // ── Loop
  const loopAnim = useRef(new Animated.Value(0)).current;
  const [looping, setLooping] = useState(false);
  const loopRef = useRef<Animated.CompositeAnimation | null>(null);

  const toggleLoop = () => {
    if (looping) {
      loopRef.current?.stop();
      loopAnim.setValue(0);
      setLooping(false);
    } else {
      loopRef.current = Animated.loop(
        Animated.sequence([
          Animated.timing(loopAnim, { toValue: 1, duration: 500, useNativeDriver: true }),
          Animated.timing(loopAnim, { toValue: 0, duration: 500, useNativeDriver: true }),
        ])
      );
      loopRef.current.start();
      setLooping(true);
    }
  };

  const loopScale = loopAnim.interpolate({
    inputRange: [0, 1],
    outputRange: [1, 1.2],
  });

  return (
    <>
      <Stack.Screen options={{ title: '10 · Animations' }} />
      <LessonScreen>
        {/* ── Overview ── */}
        <Section
          title="The Animated API"
          description="React Native ships with a powerful animation system -- no third-party library needed for most animations."
        >
          <InfoBox
            variant="analogy"
            title="Web Analogy"
            items={[
              'Animated API = CSS transitions/keyframes, but you control them programmatically from JS',
              'Animated.timing = transition with a fixed duration (like CSS transition: opacity 0.5s)',
              'Animated.spring = physics-based motion (like CSS spring() -- but that barely exists in browsers!)',
              'Animated.Value = a special mutable number that can change without causing a React re-render',
              'interpolate() = like CSS calc() -- maps one numeric range to another (or to colors, degrees, etc.)',
            ]}
          />

          <InfoBox
            title="How It Works"
            items={[
              'Create an Animated.Value with useRef (it must persist across renders without triggering them)',
              'Bind that value to a style property on an Animated.View (not a regular View!)',
              'Call Animated.timing() or Animated.spring() to animate the value from A to B',
              'The animation runs on the native thread (when useNativeDriver: true), so JS is free for other work',
              'This is fundamentally different from web -- React state changes re-render, Animated.Value does not',
            ]}
          />
        </Section>

        {/* ── Fade ── */}
        <Section
          title="Animated.timing -- Fade"
          description="The simplest animation. Animate opacity from 1 to 0 with a timed transition."
        >
          <DemoBox>
            <Animated.View
              style={[styles.animBox, { backgroundColor: theme.primary, opacity: fadeAnim }]}
            >
              <Text style={styles.animBoxText}>Fade Me</Text>
            </Animated.View>
            <Pressable onPress={toggleFade} style={[styles.animBtn, { backgroundColor: theme.primary }]}>
              <Text style={styles.animBtnText}>{faded ? 'Fade In' : 'Fade Out'}</Text>
            </Pressable>
          </DemoBox>

          <InfoBox
            variant="tip"
            title="Animated.timing Explained"
            items={[
              'toValue: the target value (0 for invisible, 1 for fully visible)',
              'duration: how long in milliseconds (500ms = half a second)',
              'The animation is linear by default -- add easing for curves (Easing.ease, Easing.bounce, etc.)',
              'Always call .start() at the end -- without it, nothing happens',
              '.start(callback) accepts a callback that fires when the animation finishes',
            ]}
          />
        </Section>

        {/* ── Spring ── */}
        <Section
          title="Animated.spring"
          description="Physics-based animation with friction and tension. Great for natural-feeling bounces."
        >
          <DemoBox>
            <Animated.View
              style={[
                styles.animBox,
                { backgroundColor: theme.secondary, transform: [{ scale: springAnim }] },
              ]}
            >
              <Text style={styles.animBoxText}>Spring!</Text>
            </Animated.View>
            <Pressable onPress={bounceIn} style={[styles.animBtn, { backgroundColor: theme.secondary }]}>
              <Text style={styles.animBtnText}>Bounce</Text>
            </Pressable>
          </DemoBox>

          <InfoBox
            title="Timing vs Spring"
            items={[
              'timing: you control the exact duration -- "animate over 500ms". Predictable and precise',
              'spring: you control physics params (friction, tension) -- the duration is calculated for you',
              'Low friction (2-4) = very bouncy, high friction (10+) = smooth deceleration',
              'High tension (100+) = snappy, low tension (20-40) = lazy and slow',
              'Use spring for UI that should feel "alive" -- button presses, card flips, pull-to-refresh',
              'Use timing for progress bars, fades, or anything that needs exact timing',
            ]}
          />
        </Section>

        {/* ── Slide ── */}
        <Section
          title="Slide with translateX"
          description="Use transform: [{ translateX }] to slide elements horizontally or vertically."
        >
          <DemoBox>
            <View style={styles.slideContainer}>
              <Animated.View
                style={[
                  styles.animBox,
                  { backgroundColor: theme.info, transform: [{ translateX: slideAnim }] },
                ]}
              >
                <Text style={styles.animBoxText}>Slide</Text>
              </Animated.View>
            </View>
            <Pressable onPress={toggleSlide} style={[styles.animBtn, { backgroundColor: theme.info }]}>
              <Text style={styles.animBtnText}>{slid ? 'Slide Out' : 'Slide In'}</Text>
            </Pressable>
          </DemoBox>
        </Section>

        {/* ── Rotation ── */}
        <Section
          title="Interpolation — Rotate"
          description="interpolate() maps a 0→1 animated value to any range — here, degrees for rotation."
        >
          <DemoBox>
            <Animated.View
              style={[
                styles.animBox,
                { backgroundColor: theme.warning, transform: [{ rotate: rotation }] },
              ]}
            >
              <Text style={styles.animBoxText}>Spin</Text>
            </Animated.View>
            <Pressable onPress={spin} style={[styles.animBtn, { backgroundColor: theme.warning }]}>
              <Text style={styles.animBtnText}>Spin 360°</Text>
            </Pressable>
          </DemoBox>

          <InfoBox
            title="Interpolation Explained"
            items={[
              'interpolate() maps one range of values to another -- like a converter',
              'inputRange: [0, 1] and outputRange: ["0deg", "360deg"] means 0 maps to 0 degrees, 1 maps to 360',
              'At 0.5, the animated value would be "180deg" -- it interpolates linearly between stops',
              'You can map to strings (degrees, colors), numbers (sizes), or multi-stop ranges',
              'Example: opacity 0-1 can map to translateY [100, 0] -- fade in while sliding up',
              'Think of it as a value transformer sitting between your Animated.Value and the style prop',
            ]}
          />
        </Section>

        {/* ── Color ── */}
        <Section
          title="Color Interpolation"
          description="Animate colors by interpolating between values. Requires useNativeDriver: false."
        >
          <DemoBox>
            <Animated.View style={[styles.animBox, { backgroundColor: bgColor }]}>
              <Text style={styles.animBoxText}>Color</Text>
            </Animated.View>
            <Pressable onPress={animateColor} style={[styles.animBtn, { backgroundColor: theme.primary }]}>
              <Text style={styles.animBtnText}>Next Color</Text>
            </Pressable>
          </DemoBox>
        </Section>

        {/* ── Sequence ── */}
        <Section
          title="Sequence & Parallel"
          description="Animated.sequence runs animations one after another. Animated.parallel runs them at the same time."
        >
          <DemoBox>
            <Animated.View
              style={[
                styles.animBox,
                {
                  backgroundColor: theme.success,
                  opacity: seqAnim.interpolate({ inputRange: [0, 1], outputRange: [0.3, 1] }),
                  transform: [{ scale: seqScale }],
                },
              ]}
            >
              <Text style={styles.animBoxText}>Sequence</Text>
            </Animated.View>
            <Pressable onPress={runSequence} style={[styles.animBtn, { backgroundColor: theme.success }]}>
              <Text style={styles.animBtnText}>Play Sequence</Text>
            </Pressable>
          </DemoBox>

          <InfoBox
            variant="tip"
            title="Composing Animations"
            items={[
              'Animated.sequence([a, b, c]) -- runs a, waits for it to finish, then b, then c',
              'Animated.parallel([a, b]) -- runs a and b at the same time',
              'Animated.stagger(delay, [a, b, c]) -- starts each animation with a delay between them',
              'You can nest these: sequence([parallel([a, b]), c]) -- run a+b together, then c',
              'Great for complex entrance animations: fade in + slide up at the same time, then scale',
            ]}
          />
        </Section>

        {/* ── Loop ── */}
        <Section
          title="Animated.loop"
          description="Repeat an animation indefinitely. Call .stop() to cancel it."
        >
          <DemoBox>
            <Animated.View
              style={[
                styles.animBox,
                { backgroundColor: theme.error, transform: [{ scale: loopScale }] },
              ]}
            >
              <Text style={styles.animBoxText}>{looping ? 'Pulsing...' : 'Pulse'}</Text>
            </Animated.View>
            <Pressable onPress={toggleLoop} style={[styles.animBtn, { backgroundColor: theme.error }]}>
              <Text style={styles.animBtnText}>{looping ? 'Stop' : 'Start Loop'}</Text>
            </Pressable>
          </DemoBox>
        </Section>

        {/* ── useNativeDriver ── */}
        <Section
          title="useNativeDriver: true"
          description="The single most important performance flag in React Native animations."
        >
          <DemoBox>
            <Text style={{ color: theme.textSecondary, lineHeight: 20 }}>
              Always set useNativeDriver: true when animating transform and opacity — it runs on
              the native thread for 60fps.{'\n\n'}
              Set it to false for layout properties (width, height, backgroundColor, margin) that
              can only animate on the JS thread.
            </Text>
          </DemoBox>

          <InfoBox
            title="Why useNativeDriver Matters"
            items={[
              'Without it: JS thread calculates each frame -> sends to native -> renders. If JS is busy, animation stutters',
              'With it: the entire animation is serialized and sent to the native thread ONCE, then runs independently',
              'The native thread renders at 60fps regardless of what JS is doing (API calls, state updates, etc.)',
              'Works with: transform (translateX/Y, scale, rotate) and opacity',
              'Does NOT work with: width, height, backgroundColor, margin, padding, borderRadius',
            ]}
          />

          <InfoBox
            variant="warning"
            title="Common Animation Mistakes"
            items={[
              'Using useState to animate -- causes re-renders on every frame (use Animated.Value instead)',
              'Forgetting useRef for Animated.Value -- without it, a new value is created every render',
              'Mixing native and non-native drivers on the same Animated.Value -- this will crash',
              'Not calling .start() -- the animation is configured but never actually runs',
              'Animating layout props with useNativeDriver: true -- RN will throw an error at runtime',
            ]}
          />

          <InfoBox
            variant="analogy"
            title="The Two-Thread Mental Model"
            items={[
              'Think of RN as two workers: JS thread (your React code) and Native thread (renders pixels)',
              'useNativeDriver: false = JS worker calculates every frame and yells instructions across the room',
              'useNativeDriver: true = JS worker hands over the full choreography sheet, native worker performs it solo',
              'For complex apps, consider react-native-reanimated -- it runs ALL animation logic on the native thread',
            ]}
          />
        </Section>
      </LessonScreen>
    </>
  );
}

const styles = StyleSheet.create({
  animBox: {
    width: 100,
    height: 100,
    borderRadius: 16,
    justifyContent: 'center',
    alignItems: 'center',
    alignSelf: 'center',
  },
  animBoxText: {
    color: '#FFF',
    fontWeight: '700',
    fontSize: 15,
  },
  animBtn: {
    paddingVertical: 12,
    borderRadius: 10,
    alignItems: 'center',
    marginTop: 12,
  },
  animBtnText: {
    color: '#FFF',
    fontWeight: '600',
    fontSize: 14,
  },
  slideContainer: {
    overflow: 'hidden',
  },
});
