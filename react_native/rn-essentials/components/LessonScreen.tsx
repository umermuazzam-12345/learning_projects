import { ScrollView, StyleSheet } from 'react-native';
import { useTheme } from '@/context/ThemeContext';

interface LessonScreenProps {
  children: React.ReactNode;
}

export function LessonScreen({ children }: LessonScreenProps) {
  const { theme } = useTheme();

  return (
    <ScrollView
      style={[styles.container, { backgroundColor: theme.background }]}
      contentContainerStyle={styles.content}
      showsVerticalScrollIndicator={false}
    >
      {children}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
  content: {
    padding: 20,
    paddingBottom: 40,
  },
});
