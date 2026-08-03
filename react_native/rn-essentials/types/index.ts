export interface Lesson {
  id: string;
  title: string;
  description: string;
  icon: string;
  route: string;
}

export interface User {
  id: number;
  name: string;
  email: string;
  avatar?: string;
}

export interface Post {
  userId: number;
  id: number;
  title: string;
  body: string;
}

export interface Todo {
  userId: number;
  id: number;
  title: string;
  completed: boolean;
}

export interface FormErrors {
  [key: string]: string;
}
