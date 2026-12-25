// Bind this script to the Google Form. Install intakeOnSubmit as a From form / On form submit trigger.
function intakeOnSubmit(event) {
  if (!event || !event.response) throw new Error('Run this via the Google Form submit trigger.');

  const answers = Object.fromEntries(event.response.getItemResponses().map(item => [
    item.getItem().getTitle(),
    String(item.getResponse()).trim()
  ]));
  const action = answers.Action;
  if (!['Project note', 'Try a quest', 'Send an idea', 'Step out'].includes(action)) {
    throw new Error('Unknown or missing action.');
  }
  if (!answers.Quest || !answers.Message) throw new Error('Quest and Message are required.');

  const properties = PropertiesService.getScriptProperties();
  const repository = properties.getProperty('GITHUB_INBOX_REPOSITORY');
  const token = properties.getProperty('GITHUB_INBOX_TOKEN');
  if (!repository || !/^[\w.-]+\/[\w.-]+$/.test(repository) || !token) {
    throw new Error('Set GITHUB_INBOX_REPOSITORY and GITHUB_INBOX_TOKEN in Script Properties.');
  }

  const repo = githubInboxRequest(repository, token, '');
  if (repo.private !== true || repo.has_issues !== true) {
    throw new Error('The intake repository must be private with Issues enabled.');
  }

  const titleQuest = answers.Quest.replace(/[\r\n@]/g, ' ').slice(0, 100);
  const submitted = [
    'Quest: ' + answers.Quest.slice(0, 120),
    'From: ' + (answers['Name or contact'] || 'Not supplied').slice(0, 160),
    '',
    answers.Message.slice(0, 3500)
  ].join('\n').split(/\r?\n/).map(line => '    ' + line).join('\n');

  githubInboxRequest(repository, token, '/issues', {
    title: action + ' · ' + titleQuest,
    body: 'Google Forms response ' + event.response.getId() + '\n\n' + submitted
  });
}

function githubInboxRequest(repository, token, path, payload) {
  const options = {
    headers: {
      Authorization: 'Bearer ' + token,
      Accept: 'application/vnd.github+json',
      'X-GitHub-Api-Version': '2022-11-28'
    },
    followRedirects: false,
    muteHttpExceptions: true
  };
  if (payload) {
    options.method = 'post';
    options.contentType = 'application/json';
    options.payload = JSON.stringify(payload);
  }
  const response = UrlFetchApp.fetch('https://api.github.com/repos/' + repository + path, options);
  const expectedStatus = payload ? 201 : 200;
  if (response.getResponseCode() !== expectedStatus) {
    throw new Error('GitHub rejected the request (HTTP ' + response.getResponseCode() + ').');
  }
  return JSON.parse(response.getContentText());
}
