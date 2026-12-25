/** 경력, 학력, 자격, 강점의 정본. 화면, JSON-LD, llms.txt가 모두 여기서 읽는다. */
export const currentRole = { org: '알파코', team: 'AX혁신실', title: 'AX팀장' };

/** 교사 경력은 경찬님 결정으로 하나로 묶는다(2026-12-25). */
export const jobs = [
  { period: '2026 ~ 현재', org: '알파코 AX혁신실', role: 'AX팀장', detail: '기업과 기관의 AI 전환(AX)을 맡고 있습니다.', places: [] as string[] },
  {
    period: '2013 ~ 2025', org: '한국과 미국의 중고등학교', role: '수학교사, 정보교사',
    detail: '수학으로 시작해 정보, 인공지능 기초, 인공지능 수학까지 가르쳤습니다.',
    places: ['광성드림학교 (수학, 정보)', '정신여자고등학교', '헤이븐기독학교', '한영외국어고등학교', '미국 뉴저지 Frank R. Conwell Middle School'],
  },
];

export const schools = [
  { period: '2026 ~ 현재', school: '고려대학교 SW·AI 융합대학원', major: '인공지능융합 석사과정', status: '재학 중' },
  { period: '2022', school: '한양사이버대학교', major: '컴퓨터공학과', status: '졸업' },
  { period: '2012', school: '고려대학교', major: '수학교육과', status: '졸업' },
];

export const certificates = [
  { year: '2012', name: '중등학교 정교사 2급 (수학)', issuer: '대한민국' },
  { year: '2014', name: 'Standard Certificate, Mathematics', issuer: '미국 뉴저지주' },
  { year: '2023', name: '정보, 컴퓨터 부전공', issuer: '교원자격증 표시과목' },
];

export const strengths = [
  { title: '10년 넘게 교실에서 가르쳤습니다', body: '한국과 미국에서 수학과 정보를 가르쳤습니다. 처음 배우는 사람이 어디에서 멈추는지 알고, 그 지점에 맞춰 설명과 실습 순서를 정합니다.' },
  { title: '강의에서 쓰는 도구를 직접 만듭니다', body: '컴퓨터공학을 전공했습니다. 수업 도구부터 강의자료 사이트, 실시간 질문 게시판까지 직접 만들어 연수에 씁니다.' },
  { title: '지금 회사에서 AX를 맡고 있습니다', body: '알파코 AX혁신실에서 AX팀장으로 일하며 고려대학교에서 AI를 연구합니다. 현장에서 겪은 문제와 최근 기술을 강의에 담습니다.' },
];
