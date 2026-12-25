import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
sub('il2c/exports.txt','type I2.Loc.Localize\n','type I2.Loc.Localize\ntype I2.Loc.LocalizationManager\nmethod I2.Loc.Localize::OnLocalize\n')
sub('engine/home.cpp','std::string text_of(Transform* t) { if (!t) return ""; std::string s;','''static void translate(Transform* t) { // the texts of a window that was never open hold the authors' first draft: the game only puts the words of the present language there when it opens
  for (Comp* c : t->go->comps) if (c->cls == C_Mono && is_a(c->mt, &TI_I2_Loc_Localize)) if (((O_I2_Loc_Localize*)W(c))->f_LastLocalizedLanguage != SF_I2_Loc_LocalizationManager.f_mCurrentLanguage) guard("translation", [&] { I2_Loc_Localize_OnLocalize(W(c), true); }); }
std::string text_of(Transform* t) { if (!t) return ""; if (!t->go->active) translate(t); std::string s;''')
