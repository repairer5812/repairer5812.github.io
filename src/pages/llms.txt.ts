import { certificates, currentRole, jobs, schools } from '../data/career';
import { contactEmail, inquiryUrl, services } from '../data/profile';
import resume from '../data/resume.json';
import { SITE } from '../data/structured';
import { cases, faqs, lectures, programs } from '../data/training';

/** AI 검색과 에이전트용 요약(https://llmstxt.org). 화면과 같은 데이터에서 만든다. */
export function GET() {
  const list = (items: string[]) => items.map((item) => `- ${item}`).join('\n');
  const body = `# 최경찬 (Kyungchan Choi)

> ${currentRole.org} ${currentRole.team} ${currentRole.title}. 한국과 미국 뉴저지에서 수학을 가르쳤고 광성드림학교에서 수학교사와 정보교사로 5년 일했습니다. 고려대학교에서 인공지능융합 석사과정을 밟으며 AX 컨설팅, AI 교육, AI 강의를 합니다.

English: Kyungchan Choi leads the AX (AI transformation) team at Alpaco in Korea. He is a former mathematics and informatics teacher in Korea and New Jersey, USA, and an M.S. student in AI convergence at Korea University. He designs and teaches AI training for teachers, instructors and the general public, and offers AX consulting.

## 주요 페이지

- [소개](${SITE}/about/): 경력, 학력, 자격
- [강의와 연수](${SITE}/training/): 진행한 연수, 기획한 교육 사업, 자주 묻는 질문
- [블로그](${SITE}/blog/): AI 학습과 개발 기록
- [공부 노트](${new URL('/공부/', SITE).href}): 대학원 과목별 복습 자료

## 하는 일

${list(services.map((s) => `${s.name}: ${s.description}`))}

## 경력

${list(jobs.map((j) => `${j.period}: ${j.org}, ${j.role}${j.places.length ? `. ${j.places.join(', ')}` : ''}`))}

## 학력

${list(schools.map((s) => `${s.school} ${s.major}, ${s.status}`))}

## 자격

${list(certificates.map((c) => `${c.name}, ${c.issuer}, ${c.year}`))}

## 직접 강의한 연수

${list([...cases.map((c) => `${c.record}: ${c.title}. 대상은 ${c.audience}`), ...lectures.map((c) => `${c.year} ${c.title}: ${c.client}`)])}

## 기획하고 운영한 교육 사업

${list(programs.map((p) => `${p.year} ${p.title}: ${p.role}`))}

## 직접 만든 공개 자료

${list(resume.projects.map((p) => `[${p.name}](${new URL(p.url, SITE).href}): ${p.summary}`))}

## 자주 묻는 질문

${faqs.map((f) => `### ${f.q}\n\n${f.a}`).join('\n\n')}

## 문의

- [문의 신청서](${inquiryUrl})
- 이메일: ${contactEmail}
`;
  return new Response(body, { headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
}
