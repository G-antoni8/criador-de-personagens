-- Roblox Studio: pinta o Cavalheiro importado de uma vez.
-- 1) Importe export/Cavalheiro.fbx (Arquivo > Importar 3D).
-- 2) Clique no modelo importado no Explorer.
-- 3) Cole este script na Command Bar (Ver > Command Bar) e aperte Enter.

local CORES = {
	Casaco = "1E2742", Lapela = "33416E", Colete = "B98A3A", GolaColete = "9A6A28",
	Camisa = "EEEAE0", Gravata = "2546A8", Pele = "E9A87E", Maos = "E9A87E",
	Nariz = "E59C74", Cabelo = "857A72", Sobrancelhas = "5E5048", Bigode = "4A2C1A",
	Olhos = "F7F4EE", Pupilas = "3B2212", Boca = "4A1418", Dentes = "F5F1E4",
	Lingua = "D8606C", Chapeu = "7A4426", FaixaCouro = "3B2214", Latao = "C08A35",
	Lentes = "2C5562", MostradorBranco = "F0E8D2", Ponteiro = "A3221E",
	Sapatos = "17171B", Bengala = "141416",
}

local modelo = game.Selection:Get()[1]
assert(modelo, "Selecione o modelo importado no Explorer antes de rodar")

local pintadas, faltando = 0, {}
for _, p in modelo:GetDescendants() do
	if p:IsA("MeshPart") then
		local hex = CORES[p.Name]
		if hex then
			p.Color = Color3.fromHex(hex)
			p.Material = (p.Name == "Latao") and Enum.Material.Metal or Enum.Material.SmoothPlastic
			p.TextureID = ""
			pintadas += 1
		else
			table.insert(faltando, p.Name)
		end
	end
end
print("Pecas pintadas:", pintadas, "| sem cor na lista:", table.concat(faltando, ", "))
