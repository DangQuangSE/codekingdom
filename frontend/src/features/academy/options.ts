import type { AnswerResult } from "../../api/client";

export type OptionState = "open" | "right" | "wrong" | "other";

/** Câu trả lời đã gửi, và kết quả khi server chấm xong. */
export type Reply = { answer: string; result: AnswerResult | undefined };

export function optionState(option: string, reply: Reply | undefined): OptionState {
  if (!reply?.result) return "open";
  const { is_correct: isCorrect, correct_answer: correctAnswer } = reply.result;
  const isChosen = option === reply.answer;
  if (isCorrect ? isChosen : option === correctAnswer) return "right";
  return isChosen ? "wrong" : "other";
}

type KeyPress = Pick<KeyboardEvent, "ctrlKey" | "metaKey" | "altKey" | "repeat">;

/** Bỏ qua tổ hợp phím của trình duyệt và phím bị giữ. */
export const isShortcut = ({ ctrlKey, metaKey, altKey, repeat }: KeyPress) =>
  !(ctrlKey || metaKey || altKey || repeat);

/** Phím A đến D hoặc 1 đến 4 chọn đáp án theo thứ tự. */
export function optionForKey(options: readonly string[], key: string): string | undefined {
  if (!/^[a-z1-9]$/i.test(key)) return undefined;
  const letter = key.toLowerCase().charCodeAt(0) - "a".charCodeAt(0);
  return options[letter >= 0 ? letter : Number(key) - 1];
}

export const optionLetter = (index: number) => String.fromCharCode("A".charCodeAt(0) + index);
