import { Stack } from 'expo-router';
import { useTheme } from '@/context/ThemeContext';

export default function LessonsLayout() {
  const { theme } = useTheme();

  return (
    <Stack
      screenOptions={{
        headerStyle: { backgroundColor: theme.surface },
        headerTintColor: theme.text,
        headerTitleStyle: { fontWeight: '600', fontSize: 16 },
        contentStyle: { backgroundColor: theme.background },
        headerShadowVisible: false,
      }}
    />
  );
}
