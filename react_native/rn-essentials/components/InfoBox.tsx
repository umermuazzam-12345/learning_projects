import { View, Text, StyleSheet } from 'react-native';
import { useTheme } from '@/context/ThemeContext';

interface InfoBoxProps {
  title?: string;
  items?: string[];
  children?: React.ReactNode;
  variant?: 'concept' | 'tip' | 'warning' | 'analogy';
}

const ICONS: Record<string, string> = {
  concept: '💡',
  tip: '✅',
  warning: '⚠️',
  analogy: '🔗',
};

export function InfoBox({ title, items, children, variant = 'concept' }: InfoBoxProps) {
  const { theme } = useTheme();

  const bgColor =
    variant === 'tip'
      ? theme.success + '14'
      : variant === 'warning'
        ? theme.warning + '14'
        : variant === 'analogy'
          ? theme.secondary + '14'
          : theme.primary + '14';

  const borderColor =
    variant === 'tip'
      ? theme.success + '40'
      : variant === 'warning'
        ? theme.warning + '40'
        : variant === 'analogy'
          ? theme.secondary + '40'
          : theme.primary + '40';

  return (
    <View style={[styles.container, { backgroundColor: bgColor, borderColor }]}>
      {title && (
        <Text style={[styles.title, { color: theme.text }]}>
          {ICONS[variant]} {title}
        </Text>
      )}
      {items?.map((item, i) => (
        <Text key={i} style={[styles.item, { color: theme.textSecondary }]}>
          • {item}
        </Text>
      ))}
      {children}
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    borderWidth: 1,
    borderRadius: 10,
    padding: 14,
    gap: 4,
  },
  title: {
    fontSize: 14,
    fontWeight: '700',
    marginBottom: 4,
  },
  item: {
    fontSize: 13,
    lineHeight: 20,
    paddingLeft: 4,
  },
});
