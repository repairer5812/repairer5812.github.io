/** 검색 엔진과 AI 검색이 읽는 JSON-LD. 화면과 같은 데이터에서 만든다. */
import { contactEmail } from './profile';
import { certificates, currentRole, schools } from './career';

export const SITE = 'https://repairer5812.github.io';
const personId = `${SITE}/#person`;
const websiteId = `${SITE}/#website`;

const person = {
  '@type': 'Person',
  '@id': personId,
  name: '최경찬',
  alternateName: ['Kyungchan Choi', 'repairer5812'],
  url: `${SITE}/`,
  image: `${SITE}/images/portrait.jpg`,
  email: `mailto:${contactEmail}`,
  jobTitle: currentRole.title,
  worksFor: { '@type': 'Organization', name: currentRole.org, department: { '@type': 'Organization', name: currentRole.team } },
  description: '알파코 AX혁신실 AX팀장. 한국과 미국에서 수학을, 광성드림학교에서 정보를 가르친 교사 출신으로 AI 교육과 AX 컨설팅을 합니다.',
  affiliation: { '@type': 'CollegeOrUniversity', name: schools[0].school },
  alumniOf: schools.slice(1).map((s) => ({ '@type': 'CollegeOrUniversity', name: s.school })),
  hasCredential: certificates.map((c) => ({ '@type': 'EducationalOccupationalCredential', name: c.name })),
  knowsAbout: ['AX 컨설팅', 'AI 교육', '바이브코딩', 'AI 에이전트', '생성형 AI', '교원 연수', '수학교육', '정보교육', '선형대수학'],
  knowsLanguage: ['ko', 'en'],
  sameAs: ['https://github.com/repairer5812'],
};

const website = {
  '@type': 'WebSite', '@id': websiteId, url: `${SITE}/`, name: '최경찬', alternateName: 'Kyungchan Choi',
  inLanguage: 'ko-KR', publisher: { '@id': personId },
};

export function pageGraph(url: string, title: string, description: string, extra: object[] = [], pageType = 'WebPage') {
  const page = {
    '@type': pageType, '@id': `${url}#webpage`, url, name: title, description, inLanguage: 'ko-KR',
    isPartOf: { '@id': websiteId },
    ...(pageType === 'ProfilePage' ? { mainEntity: { '@id': personId } } : { about: { '@id': personId } }),
  };
  return { '@context': 'https://schema.org', '@graph': [person, website, page, ...extra] };
}

export const articleNode = (url: string, headline: string, description: string, date: Date) => ({
  '@type': 'BlogPosting', '@id': `${url}#article`, url, headline, description, datePublished: date.toISOString(),
  inLanguage: 'ko-KR', author: { '@id': personId }, mainEntityOfPage: { '@id': `${url}#webpage` },
});

export const faqNode = (faqs: { q: string; a: string }[]) => ({
  '@type': 'FAQPage', '@id': `${SITE}/training/#faq`,
  mainEntity: faqs.map(({ q, a }) => ({ '@type': 'Question', name: q, acceptedAnswer: { '@type': 'Answer', text: a } })),
});
