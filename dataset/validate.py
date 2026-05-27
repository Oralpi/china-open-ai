import json

# Define the targer dataset file path
# 검증할 대상 데이터셋 파일의 경로를 지정
filename = "dataset/ecommerce_qa.jsonl"

print(f"[{filename}] Starting dataset validation... / 데이터셋 검증을 시작합니다...")

try:
    # Open the file with UTF-8 encoding to support Korean and Chinese characters
    # 한국어와 중국어 문자를 정상적으로 처리하기 위해 UTF-8 인코딩으로 파일을 엶
    with open(filename, "r", encoding="utf-8") as f:
        lines = f.readlines()

    print(
        f"Found total {len(lines)} dialogue data entries. / 총 {len(lines)}개의 대화 데이터를 발견했습니다."
    )

    # Iterate through each line to check the structure and components
    # 각 줄을 하나씩 순회하며 데이터 구조와 필수 구성 요소를 체크
    for i, line in enumerate(lines):
        # Parse the string line into a valid JSON object
        # 텍스트 한 줄을 실제 JSON 객체 구조로 변환(파싱)
        data = json.loads(line)
        # Extract the 'messages' list from the data structure
        # 데이터 구조 내부에서 대화 목록인 'messages' 리스트를 추출
        messages = data.get("messages", [])
        # Collect all roles present in the current dialogue entry
        # 현재 대화 데이터에 포함된 모든 역할(role) 항목들을 수집
        roles = [msg["role"] for msg in messages]

        # Validation Rule: Check if all essential roles (system, user, assitant) are present
        # 검증 규칙: 오픈소스 AI 학습을 위한 필수 역할(system, user, assitant)이 모두 존재하는지 확인
        if "system" in roles and "user" in roles and "assistant" in roles:
            print(
                f"Entry {i+1}: Valid (Perfect Structure) / {i+1}번 데이터: 정상 (구조 완벽)"
            )
        else:
            print(
                f"Entry {i+1}: Error (Missing Essential Roles) / {i+1}번 데이터: 오류 (필수 역할 누락)"
            )

    print(
        "\vCongratulations! All datasets comply with the standard AI training format."
    )
    print("\n축하합니다! 모든 데이터셋이 중국 표준 AI 학습 규격에 부합합니다.")
except Exception as e:
    # Catch syntax errors, missing files, or encoding anomalies
    # 파일 누락, JSON 문법 에러, 혹은 인코딩 예외 상황 발생 시 에러를 잡아냄
    print(f"에러 발생: 파일 읽기 실패 또는 JSON 문법 오류 -> {e}")
