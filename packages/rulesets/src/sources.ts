/** Exact reviewed source snapshot; printing versions remain unconfirmed. */
export const WAR_RECORD_HASHES: Readonly<Record<string, string>> = Object.freeze({
  '0101': 'e9d3b64cc2270d5d91ea20eda87edd072e9fe33f4eaf1cf5fcd16efd6c49c07b',
  '010101b': 'a15506428bd00e28934c280af10fad3747652c01f70c17840239cd4dca09b2f7',
  '010104': '610a059dfe15021f6bd1748267cc692dec783428f4288be1d6139e7626231a3e',
  '010104b': '6ca692224ec1f26ea85f6086ad5ecd2c605bd926a8cb5acaa7ce903931fa3d42',
  '010105': 'c4f9f3e7040998022905546d739092819a57ae20a78826e02b29b7529cd71fcf',
  '010106': '9399a9ed224037ece89876165d7e9794ada83568322e072da3a85c63cc93a76b',
  '010107': '71a94e721b0b483d5769fa1aebf088fb2b049ec3f06c3fe3baf51db698957456',
  '010108': '99b13ac85e4d9311c5883f35895e05cbe5ef071caeca5e944ca521eb6b44a4cf',
  '010109': 'ba0f76cb1e769f08a23a6bf3158005e0b95e48cd319c3225d617d1be1ad79511',
  '010110': '8db970921038f287c405a4eda3b0d9892d464c34cbeeaff12096d7277946cd56',
  '010180': 'a0d10d224b60807310a0e4a3f921463f3483ef9c157a7290b1ac8a1c9c9dd14f',
  '010198': '00bc28e52b1d384ed65839478bd7aed5cb16001eff1ccadc3be2a523434a4a9f',
  '010199': '1bd17f1dcd9e990173d3eedbd4a5eaf91bf3d7617c1c2005e5af09b0751000a4',
  '0105': '9594b54c26170996adfbbff1d59d2b570c7f1d11ad8502a1ad336ffc0368974d',
  '010501b': 'a0f1d74b03b80383b95e18626bed1ca63ccd55dc5a5c1b2215a2ec9c51eba1ac',
  '010504': '945b37a7c27bfcbfc09f2da407b75f34fdf277f83e60b2a6aa6e12df62fa315a',
  '010504b': '4fa3154d4925079f441bdceb00acbfb6528c23e5d4de8911cc66f0eaab987635',
  '010505': 'b503be4ede4999522bb89751d9a2e21e1d37b427762a2a0c7521eec857bcfcd7',
  '010506': '618e2d0d1c8535de27e54c56ffe861b71ad8259c2a966cdb8f20109942bf609e',
  '010507': 'af15bbd5a14b5f181010c257a9e4fa06bf397e810b9378fccc0cc3b24e84eb99',
  '010508': '3dce87a9f165436058e54bdd04dc06ee8c0df31369cb9443f0eda5bf3cccbd9e',
  '010509': '6bcae8ed695710c3564a7e7c699bb37aae0f21540f690a05ec704505689c0ce4',
  '010510': 'c962b5888717a501bd65d842190a0fc5bc83aa932a0eb7bdd4fb773a978b18fe',
  '010595': '36b6d305b2506f262784f0a1e26909a6b8ae24082a9b0d5d71a53e030a4a1bc3',
  '010596': 'e1d18a4df19dae82d339346483e43b1ac4c4bfb88065595eb487cf12081b1a74',
  '010597': 'd1d2f33ea6c82aba1642e748bf217e3d8c0e3aabd3107813202e475347701f3e',
  '010598': '22b53ae642deff3fc1bbe1f317aa97bb373425bec3eb002a18928f2f013b8066',
  '010599': 'c28de88ff597820fa64bcbf17282afc9afbde538bfb0892641e36ed67375cf18',
});

export const WAR_DOCUMENT_HASHES: Readonly<Record<string, string>> = Object.freeze({
  'docs/rules/rulebook/rulebook-cn-a.md': '90d78079e28d0aa3bca015a1fcfa7cfb5515bbe978cd966a4e5cfae3b03e97d9',
  'docs/rules/rulebook/rulebook-cn-b.md': 'dd2a3ebf7baf57a8efb2f1eb01ff1d4579f4cc7a7a07ac3f1928bfe7341ed21c',
  'docs/rules/bases/通用招式库.md': '0a78267b6533ecf1e72cb410a781a43769dedc530b3d46d8861dc963cae5dd08',
});

export const WAR_SOURCE_MANIFEST = Object.freeze({
  implementationVersion: 'war-pair-0.1.0',
  rulesBaseline: 'v4.2',
  printingVersion: null,
  cardSourceNature: 'repository-English-transcription',
  commonBaseSourceNature: 'repository-Markdown-compilation',
  notes: [
    '所列 SHA-256 锁定本地英文资料与规则转录；卡牌印次仍未知。',
    '六张公共招式采用本地 v4.2 汇总，结合规则书卡图文字；汇总未升级为原卡核验。',
    '中文展示资料独立替换，不参与规则装配。',
  ],
  records: WAR_RECORD_HASHES,
  documents: WAR_DOCUMENT_HASHES,
});
