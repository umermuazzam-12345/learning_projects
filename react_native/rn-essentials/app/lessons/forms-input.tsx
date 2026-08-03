import { useState, useRef } from 'react';
import {
  View,
  Text,
  TextInput,
  Pressable,
  KeyboardAvoidingView,
  Platform,
  StyleSheet,
  Alert,
} from 'react-native';
import { Stack } from 'expo-router';
import { LessonScreen } from '@/components/LessonScreen';
import { Section } from '@/components/Section';
import { DemoBox } from '@/components/DemoBox';
import { useTheme } from '@/context/ThemeContext';
import { InfoBox } from '@/components/InfoBox';
import { useForm } from '@/hooks/useForm';

interface SignupForm {
  name: string;
  email: string;
  password: string;
  bio: string;
}

function validate(values: SignupForm) {
  const errors: Record<string, string> = {};
  if (!values.name.trim()) errors.name = 'Name is required';
  if (!values.email.includes('@')) errors.email = 'Invalid email address';
  if (values.password.length < 6) errors.password = 'Min 6 characters';
  return errors;
}

export default function FormsInputLesson() {
  const { theme } = useTheme();
  const [basicText, setBasicText] = useState('');
  const [searchText, setSearchText] = useState('');

  const emailRef = useRef<TextInput>(null);
  const passwordRef = useRef<TextInput>(null);
  const bioRef = useRef<TextInput>(null);

  const { values, errors, touched, setValue, setFieldTouched, handleSubmit, reset } =
    useForm<SignupForm>({ name: '', email: '', password: '', bio: '' }, validate);

  const fieldError = (field: keyof SignupForm) =>
    touched[field] && errors[field] ? errors[field] : null;

  return (
    <>
      <Stack.Screen options={{ title: '04 · Forms & Input' }} />
      <KeyboardAvoidingView
        behavior={Platform.OS === 'ios' ? 'padding' : undefined}
        style={{ flex: 1 }}
      >
        <LessonScreen>
          {/* ── Basic TextInput ── */}
          <Section
            title="TextInput Basics"
            description="TextInput is the only user-typeable component. It must be controlled with value + onChangeText."
          >
            <InfoBox
              title="TextInput = The Only Input"
              items={[
                'Unlike web, there is only ONE text input component for everything',
                'No separate <input>, <textarea>, <select> -- just TextInput with different props',
                'Must be controlled: value + onChangeText (same pattern as React web)',
                'onChangeText gives you the string directly (NOT an event object like onChange on web)',
              ]}
            />
            <InfoBox
              variant="analogy"
              title="Web Analogy"
              items={[
                'TextInput = <input type="text"> (or <textarea> with multiline prop)',
                'onChangeText = (text) => ... vs web onChange = (e) => e.target.value',
                'placeholderTextColor = CSS ::placeholder color (must be set explicitly)',
                'secureTextEntry = <input type="password"> equivalent',
              ]}
            />
            <DemoBox label="Controlled Input">
              <TextInput
                style={[styles.input, { color: theme.text, borderColor: theme.border, backgroundColor: theme.surface }]}
                placeholder="Type something..."
                placeholderTextColor={theme.textTertiary}
                value={basicText}
                onChangeText={setBasicText}
              />
              <Text style={[styles.charCount, { color: theme.textTertiary }]}>
                Characters: {basicText.length}
              </Text>
            </DemoBox>
          </Section>

          {/* ── Keyboard Types ── */}
          <Section
            title="Keyboard Types"
            description="keyboardType changes the virtual keyboard layout. Use the right one for better UX."
          >
            <InfoBox
              variant="tip"
              title="When to Use Each Keyboard"
              items={[
                'default -- general text (names, messages, freeform content)',
                'email-address -- shows @ and . prominently (login/signup email fields)',
                'numeric -- number pad only (age, quantity, OTP codes)',
                'phone-pad -- numbers with + * # (phone number fields)',
                'url -- shows / and .com key (URL input fields)',
                'decimal-pad -- numbers with decimal point (price, weight inputs)',
              ]}
            />
            <InfoBox
              variant="warning"
              title="Gotcha"
              items={[
                'keyboardType does NOT validate input -- users can still paste any text',
                'Always validate the actual value, not just the keyboard type',
                'Some keyboard types look different on iOS vs Android',
              ]}
            />
            <DemoBox>
              {(['default', 'email-address', 'numeric', 'phone-pad', 'url'] as const).map(
                (type) => (
                  <View key={type} style={styles.kbRow}>
                    <Text style={[styles.kbLabel, { color: theme.textSecondary }]}>{type}</Text>
                    <TextInput
                      style={[styles.kbInput, { color: theme.text, borderColor: theme.border, backgroundColor: theme.surface }]}
                      keyboardType={type}
                      placeholder={`${type} keyboard`}
                      placeholderTextColor={theme.textTertiary}
                    />
                  </View>
                )
              )}
            </DemoBox>
          </Section>

          {/* ── Search with Clear ── */}
          <Section
            title="Search Input"
            description="Combine returnKeyType, onSubmitEditing, and a clear button for search UX."
          >
            <InfoBox
              title="Search UX Props"
              items={[
                'returnKeyType="search" changes the keyboard return key label to "Search"',
                'onSubmitEditing fires when the user taps that return key',
                'autoCapitalize="none" prevents auto-capitalizing search queries',
                'autoCorrect={false} disables autocorrect (important for exact searches)',
              ]}
            />
            <DemoBox label="Search with Clear">
              <View style={styles.searchContainer}>
                <TextInput
                  style={[styles.searchInput, { color: theme.text, borderColor: theme.border, backgroundColor: theme.surface }]}
                  placeholder="Search..."
                  placeholderTextColor={theme.textTertiary}
                  value={searchText}
                  onChangeText={setSearchText}
                  returnKeyType="search"
                  onSubmitEditing={() => Alert.alert('Search', `Searching: ${searchText}`)}
                  autoCapitalize="none"
                  autoCorrect={false}
                />
                {searchText.length > 0 && (
                  <Pressable
                    onPress={() => setSearchText('')}
                    style={[styles.clearBtn, { backgroundColor: theme.textTertiary }]}
                  >
                    <Text style={styles.clearBtnText}>✕</Text>
                  </Pressable>
                )}
              </View>
            </DemoBox>
          </Section>

          {/* ── Form with Validation ── */}
          <Section
            title="Complete Form"
            description="Controlled form with validation, field refs for focus chaining, and error display."
          >
            <InfoBox
              title="Ref Chaining for Next Field"
              items={[
                'Create a ref for each field: useRef<TextInput>(null)',
                'Set returnKeyType="next" to show a "Next" button on the keyboard',
                'On onSubmitEditing, call nextRef.current?.focus() to jump to the next field',
                'Last field uses returnKeyType="done" or "go" to submit the form',
                'This gives users a seamless flow through the form without tapping each field',
              ]}
            />
            <InfoBox
              variant="analogy"
              title="Web Analogy"
              items={[
                'Like tabIndex + focus() on web, but critical on mobile (no Tab key!)',
                'Without ref chaining, users must manually tap each field -- poor UX',
                'onBlur for validation = same as React web onBlur for touched/dirty tracking',
                'The useForm hook here follows the same pattern as Formik or react-hook-form',
              ]}
            />
            <InfoBox
              variant="tip"
              title="Form Validation Tips"
              items={[
                'Validate on blur (onBlur) for inline feedback, not on every keystroke',
                'Show errors only after the field is touched (touched state) to avoid premature errors',
                'Use KeyboardAvoidingView to prevent the keyboard from covering form fields',
                'behavior="padding" on iOS, undefined on Android (Android handles it natively)',
              ]}
            />
            <DemoBox label="Signup Form">
              {/* Name */}
              <Text style={[styles.fieldLabel, { color: theme.text }]}>Name</Text>
              <TextInput
                style={[
                  styles.input,
                  { color: theme.text, borderColor: fieldError('name') ? theme.error : theme.border, backgroundColor: theme.surface },
                ]}
                placeholder="John Doe"
                placeholderTextColor={theme.textTertiary}
                value={values.name}
                onChangeText={(t) => setValue('name', t)}
                onBlur={() => setFieldTouched('name')}
                returnKeyType="next"
                onSubmitEditing={() => emailRef.current?.focus()}
              />
              {fieldError('name') && (
                <Text style={[styles.errorText, { color: theme.error }]}>{errors.name}</Text>
              )}

              {/* Email */}
              <Text style={[styles.fieldLabel, { color: theme.text, marginTop: 12 }]}>Email</Text>
              <TextInput
                ref={emailRef}
                style={[
                  styles.input,
                  { color: theme.text, borderColor: fieldError('email') ? theme.error : theme.border, backgroundColor: theme.surface },
                ]}
                placeholder="john@example.com"
                placeholderTextColor={theme.textTertiary}
                value={values.email}
                onChangeText={(t) => setValue('email', t)}
                onBlur={() => setFieldTouched('email')}
                keyboardType="email-address"
                autoCapitalize="none"
                returnKeyType="next"
                onSubmitEditing={() => passwordRef.current?.focus()}
              />
              {fieldError('email') && (
                <Text style={[styles.errorText, { color: theme.error }]}>{errors.email}</Text>
              )}

              {/* Password */}
              <Text style={[styles.fieldLabel, { color: theme.text, marginTop: 12 }]}>Password</Text>
              <TextInput
                ref={passwordRef}
                style={[
                  styles.input,
                  { color: theme.text, borderColor: fieldError('password') ? theme.error : theme.border, backgroundColor: theme.surface },
                ]}
                placeholder="Min 6 characters"
                placeholderTextColor={theme.textTertiary}
                value={values.password}
                onChangeText={(t) => setValue('password', t)}
                onBlur={() => setFieldTouched('password')}
                secureTextEntry
                returnKeyType="next"
                onSubmitEditing={() => bioRef.current?.focus()}
              />
              {fieldError('password') && (
                <Text style={[styles.errorText, { color: theme.error }]}>{errors.password}</Text>
              )}

              {/* Bio */}
              <Text style={[styles.fieldLabel, { color: theme.text, marginTop: 12 }]}>Bio</Text>
              <TextInput
                ref={bioRef}
                style={[
                  styles.input,
                  styles.multiline,
                  { color: theme.text, borderColor: theme.border, backgroundColor: theme.surface },
                ]}
                placeholder="Tell us about yourself..."
                placeholderTextColor={theme.textTertiary}
                value={values.bio}
                onChangeText={(t) => setValue('bio', t)}
                multiline
                numberOfLines={4}
                textAlignVertical="top"
              />

              {/* Actions */}
              <View style={styles.formActions}>
                <Pressable
                  onPress={() =>
                    handleSubmit((v) => Alert.alert('Success!', JSON.stringify(v, null, 2)))
                  }
                  style={[styles.submitBtn, { backgroundColor: theme.primary }]}
                >
                  <Text style={styles.submitBtnText}>Submit</Text>
                </Pressable>
                <Pressable
                  onPress={reset}
                  style={[styles.resetBtn, { borderColor: theme.border }]}
                >
                  <Text style={[styles.resetBtnText, { color: theme.textSecondary }]}>Reset</Text>
                </Pressable>
              </View>
            </DemoBox>
          </Section>
        </LessonScreen>
      </KeyboardAvoidingView>
    </>
  );
}

const styles = StyleSheet.create({
  input: {
    borderWidth: 1,
    borderRadius: 10,
    paddingHorizontal: 14,
    paddingVertical: 12,
    fontSize: 15,
  },
  multiline: {
    minHeight: 80,
    paddingTop: 12,
  },
  charCount: {
    fontSize: 12,
    textAlign: 'right',
    marginTop: 4,
  },
  kbRow: {
    marginBottom: 10,
  },
  kbLabel: {
    fontSize: 12,
    fontWeight: '600',
    marginBottom: 4,
    fontFamily: 'monospace',
  },
  kbInput: {
    borderWidth: 1,
    borderRadius: 8,
    paddingHorizontal: 12,
    paddingVertical: 10,
    fontSize: 14,
  },
  searchContainer: {
    position: 'relative',
  },
  searchInput: {
    borderWidth: 1,
    borderRadius: 10,
    paddingHorizontal: 14,
    paddingVertical: 12,
    paddingRight: 40,
    fontSize: 15,
  },
  clearBtn: {
    position: 'absolute',
    right: 10,
    top: 10,
    width: 24,
    height: 24,
    borderRadius: 12,
    justifyContent: 'center',
    alignItems: 'center',
  },
  clearBtnText: {
    color: '#FFF',
    fontSize: 12,
    fontWeight: '700',
  },
  fieldLabel: {
    fontSize: 14,
    fontWeight: '600',
    marginBottom: 6,
  },
  errorText: {
    fontSize: 12,
    marginTop: 4,
  },
  formActions: {
    flexDirection: 'row',
    gap: 12,
    marginTop: 16,
  },
  submitBtn: {
    flex: 2,
    paddingVertical: 14,
    borderRadius: 10,
    alignItems: 'center',
  },
  submitBtnText: {
    color: '#FFF',
    fontWeight: '700',
    fontSize: 15,
  },
  resetBtn: {
    flex: 1,
    paddingVertical: 14,
    borderRadius: 10,
    alignItems: 'center',
    borderWidth: 1,
  },
  resetBtnText: {
    fontWeight: '600',
    fontSize: 15,
  },
});
